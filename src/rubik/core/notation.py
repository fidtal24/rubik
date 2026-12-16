"""Faces, colors and moves: the single source of truth for cube notation.

Move text:
	"F"    turn the front face clockwise (as seen looking at that face)
	"F'"   counter-clockwise
	"F2"   half turn
	"F_"   turn the whole cube the way an F move turns the front face (also "F'_", "F2_")
"""
from __future__ import annotations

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


@dataclass(frozen=True)
class Move:
	face: Face
	turns: int = 1  # clockwise quarter turns as seen looking at the face: 1, 2 or 3 (3 = counter-clockwise)
	whole_cube: bool = False

	def __post_init__(self):
		object.__setattr__(self, "face", Face(self.face))
		if self.turns not in _SUFFIX_FOR_TURNS:
			raise ValueError(f"turns must be 1, 2 or 3, got {self.turns!r}")

	@classmethod
	def parse(cls, text: Union[str, "Move"]) -> "Move":
		if isinstance(text, Move):
			return text
		if not isinstance(text, str):
			raise ValueError(f"invalid move {text!r}")
		whole_cube = text.endswith("_")
		base = text[:-1] if whole_cube else text
		if not base or base[0] not in FACE_LETTERS or base[1:] not in _TURNS_FOR_SUFFIX:
			raise ValueError(f"invalid move {text!r}; expected e.g. F, F', F2 or F_")
		return cls(Face(FACE_LETTERS.index(base[0])), _TURNS_FOR_SUFFIX[base[1:]], whole_cube)

	@property
	def is_prime(self) -> bool:
		return self.turns == 3

	def inverse(self) -> "Move":
		return Move(self.face, 4 - self.turns, self.whole_cube)

	def __str__(self) -> str:
		return FACE_LETTERS[self.face] + _SUFFIX_FOR_TURNS[self.turns] + ("_" if self.whole_cube else "")

	def __repr__(self) -> str:
		return f"Move({str(self)!r})"


MoveLike = Union[str, Move]

# the 12 quarter-turn face moves.
QUARTER_TURNS = tuple(Move(face, turns) for face in Face for turns in (1, 3))


def parse_moves(moves: Union[str, Iterable[MoveLike]]) -> list[Move]:
	"""Parse "R U F'" or an iterable of move strings / Moves."""
	if isinstance(moves, str):
		moves = moves.split()
	return [Move.parse(move) for move in moves]


def format_moves(moves: Iterable[MoveLike]) -> str:
	return " ".join(str(Move.parse(move)) for move in moves)
