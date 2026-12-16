"""Faces, colors and moves: the single source of truth for cube notation.

Move text:
	"F"    turn the front face clockwise (as seen looking at that face)
	"F'"   counter-clockwise
	"F2"   half turn
	"F_"   turn the whole cube the way an F move turns the front face (also "F'_", "F2_")
	bigger cubes (standard notation):
	"2R"   turn only the second layer from the right (also "3R", ...)
	"Rw"   turn the outer 2 layers together ("3Rw": the outer 3 layers)
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from enum import IntEnum
from typing import Iterable, Union


class Face(IntEnum):
	"""Faces by position, relative to how the cube is held."""
	F = 0
	B = 1
	U = 2
	D = 3
	L = 4
	R = 5


class Color(IntEnum):
	ORANGE = 0
	RED = 1
	WHITE = 2
	YELLOW = 3
	BLUE = 4
	GREEN = 5


FACE_LETTERS = "FBUDLR"
# letters the beginner solver uses to name a face by its center color.
COLOR_LETTERS = "ORWYBG"

OPPOSITE_FACE = {Face.F: Face.B, Face.B: Face.F, Face.U: Face.D,
				 Face.D: Face.U, Face.L: Face.R, Face.R: Face.L}
OPPOSITE_COLOR = {Color.ORANGE: Color.RED, Color.RED: Color.ORANGE, Color.WHITE: Color.YELLOW,
				  Color.YELLOW: Color.WHITE, Color.BLUE: Color.GREEN, Color.GREEN: Color.BLUE}

# center colors when the cube is held in the standard orientation (orange front, white up),
# in face order F, B, U, D, L, R. Solvers name their moves relative to this orientation.
STANDARD_SCHEME = (Color.ORANGE, Color.RED, Color.WHITE, Color.YELLOW, Color.BLUE, Color.GREEN)

# outward normal of each face in 3D (x right, y up, z towards the viewer).
FACE_AXES = {Face.F: (0, 0, 1), Face.B: (0, 0, -1), Face.U: (0, 1, 0),
			 Face.D: (0, -1, 0), Face.L: (-1, 0, 0), Face.R: (1, 0, 0)}

_SUFFIX_FOR_TURNS = {1: "", 2: "2", 3: "'"}
_TURNS_FOR_SUFFIX = {suffix: turns for turns, suffix in _SUFFIX_FOR_TURNS.items()}


_MOVE_PATTERN = re.compile(r"^(?P<layer>[1-9][0-9]*)?(?P<face>[FBUDLR])(?P<wide>w)?(?P<suffix>2|')?(?P<whole>_)?$")


@dataclass(frozen=True)
class Move:
	face: Face
	turns: int = 1  # clockwise quarter turns as seen looking at the face: 1, 2 or 3 (3 = counter-clockwise)
	whole_cube: bool = False
	depth: int = 0  # first layer that turns: 0 is the face's own layer
	width: int = 1  # number of layers that turn together, starting at depth

	def __post_init__(self):
		object.__setattr__(self, "face", Face(self.face))
		if self.turns not in _SUFFIX_FOR_TURNS:
			raise ValueError(f"turns must be 1, 2 or 3, got {self.turns!r}")
		if self.depth < 0 or self.width < 1 or (self.depth > 0 and self.width > 1):
			raise ValueError("a move turns one inner layer (depth) or the outer layers (width), not both")
		if self.whole_cube and (self.depth, self.width) != (0, 1):
			raise ValueError("a whole-cube turn has no layers")

	def layers(self, n: int) -> tuple:
		"""Depths of the layers that turn on an n x n x n cube."""
		if self.whole_cube:
			return tuple(range(n))
		if self.depth + self.width > n:
			raise ValueError(f"move {self} needs a cube of at least {self.depth + self.width} layers")
		return tuple(range(self.depth, self.depth + self.width))

	@classmethod
	def parse(cls, text: Union[str, "Move"]) -> "Move":
		if isinstance(text, Move):
			return text
		if not isinstance(text, str):
			raise ValueError(f"invalid move {text!r}")
		match = _MOVE_PATTERN.match(text)
		if not match or (match["whole"] and (match["layer"] or match["wide"])):
			raise ValueError(f"invalid move {text!r}; expected e.g. F, F', F2, F_, 2F or Fw")
		layer = int(match["layer"]) if match["layer"] else None
		if match["wide"]:
			depth, width = 0, layer or 2
		else:
			depth, width = (layer or 1) - 1, 1
		return cls(Face(FACE_LETTERS.index(match["face"])), _TURNS_FOR_SUFFIX[match["suffix"] or ""],
				   bool(match["whole"]), depth, width)

	@property
	def is_prime(self) -> bool:
		return self.turns == 3

	def inverse(self) -> "Move":
		return Move(self.face, 4 - self.turns, self.whole_cube, self.depth, self.width)

	def __str__(self) -> str:
		if self.width > 2:
			prefix, wide = str(self.width), "w"
		elif self.width == 2:
			prefix, wide = "", "w"
		else:
			prefix, wide = (str(self.depth + 1) if self.depth else ""), ""
		return prefix + FACE_LETTERS[self.face] + wide + _SUFFIX_FOR_TURNS[self.turns] + ("_" if self.whole_cube else "")

	def __repr__(self) -> str:
		return f"Move({str(self)!r})"


MoveLike = Union[str, Move]

# the 12 quarter-turn face moves.
QUARTER_TURNS = tuple(Move(face, turns) for face in Face for turns in (1, 3))


def layer_moves(n: int) -> tuple:
	"""Quarter turns of every single layer of an n x n x n cube, named from the nearer face
	(middle layers of odd cubes are named from F, U and R only, so each layer appears once)."""
	moves = []
	for face in Face:
		for depth in range((n + 1) // 2):
			if n % 2 == 1 and depth == n // 2 and face in (Face.B, Face.D, Face.L):
				continue
			moves.extend(Move(face, turns, depth=depth) for turns in (1, 3))
	return tuple(moves)


def parse_moves(moves: Union[str, Iterable[MoveLike]]) -> list[Move]:
	"""Parse "R U F'" or an iterable of move strings / Moves."""
	if isinstance(moves, str):
		moves = moves.split()
	return [Move.parse(move) for move in moves]


def format_moves(moves: Iterable[MoveLike]) -> str:
	return " ".join(str(Move.parse(move)) for move in moves)
