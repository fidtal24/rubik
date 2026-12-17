"""Named cube states, and a text format for writing any cube state down.

Text format: the 6 faces in the order F B U D L R, each as N*N color letters (O R W Y B G) read
row by row, separated by spaces. A solved 3x3:
	OOOOOOOOO RRRRRRRRR WWWWWWWWW YYYYYYYYY BBBBBBBBB GGGGGGGGG
(The row and column order of each face is described in rubik.core.geometry.)

Pattern states are read-only: Cube copies them before changing anything.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

import numpy as np

from rubik.core.notation import COLOR_LETTERS, STANDARD_SCHEME, Color

O, R, W, Y, B, G = (int(c) for c in Color)


def solved(n: int = 3) -> np.ndarray:
	"""A solved n x n x n cube in the standard orientation (read-only)."""
	state = np.array([np.full((n, n), int(color)) for color in STANDARD_SCHEME])
	state.setflags(write=False)
	return state


SOLVED = solved(3)

CHECKER_BOARD = np.array([[[O, R, O], [R, O, R], [O, R, O]],
						  [[R, O, R], [O, R, O], [R, O, R]],
						  [[W, Y, W], [Y, W, Y], [W, Y, W]],
						  [[Y, W, Y], [W, Y, W], [Y, W, Y]],
						  [[B, G, B], [G, B, G], [B, G, B]],
						  [[G, B, G], [B, G, B], [G, B, G]]])
CHECKER_BOARD.setflags(write=False)


# --- text format ---

def to_text(state) -> str:
	state = np.asarray(state)
	return " ".join("".join(COLOR_LETTERS[int(v)] for v in face.ravel()) for face in state)


def from_text(text: str) -> np.ndarray:
	"""Parse the text format. Raises ValueError for anything that isn't 6 square faces of colors."""
	faces = text.split()
	if len(faces) != 6:
		raise ValueError(f"expected 6 faces separated by spaces (F B U D L R), got {len(faces)}")
	n = int(round(len(faces[0]) ** 0.5))
	if n < 2 or any(len(face) != n * n for face in faces):
		raise ValueError("every face needs the same square number of stickers (4, 9, 16, ...)")
	try:
		values = [[COLOR_LETTERS.index(letter) for letter in face.upper()] for face in faces]
	except ValueError:
		raise ValueError(f"colors are letters {' '.join(COLOR_LETTERS)}") from None
	return np.array(values).reshape(6, n, n)


# --- the pattern library ---

@dataclass(frozen=True)
class Pattern:
	name: str
	description: str
	sizes: Callable[[int], bool]  # which cube sizes it exists for
	moves: Callable[[int], str] = None  # moves from solved that make it, for size n
	state: Optional[np.ndarray] = None  # or a fixed state (one size)

	def build(self, n: int) -> np.ndarray:
		if not self.sizes(n):
			raise ValueError(f"pattern {self.name!r} doesn't exist for a {n}x{n} cube")
		if self.state is not None:
			return self.state
		from rubik.core.cube import Cube  # cube imports this module
		cube = Cube(size=n)
		cube.apply_all(self.moves(n))
		state = np.array(cube.state)
		state.setflags(write=False)
		return state


def _odd(n: int) -> bool:
	return n % 2 == 1


def _checkerboard_moves(n: int) -> str:
	"""Half turns of every second inner layer (2nd, 4th, ...) about the three axes."""
	return " ".join(f"{depth}{face}2" for face in "RUF" for depth in range(2, n, 2))


PATTERNS = {pattern.name: pattern for pattern in [
	Pattern("solved", "every face one color", lambda n: True, lambda n: ""),
	Pattern("checkerboard", "every face a checkerboard of two opposite colors", _odd, _checkerboard_moves),
	Pattern("superflip", "solved, except every edge is flipped", lambda n: n == 3,
			lambda n: "U R2 F B R B2 R U2 L B2 R U' D' R2 F R' L B2 U2 F2"),
	Pattern("six spots", "each center in a frame of the opposite color", lambda n: n == 3,
			lambda n: "U D' R L' F B' U D'"),
	Pattern("cube in cube", "a smaller cube set into one corner", lambda n: n == 3,
			lambda n: "F L F U' R U F2 L2 U' L' B D' B' L2 U"),
]}


def patterns_for_size(n: int) -> list:
	return [name for name, pattern in PATTERNS.items() if pattern.sizes(n)]


def pattern_state(name: str, n: int = 3) -> np.ndarray:
	if name not in PATTERNS:
		raise ValueError(f"unknown pattern {name!r}; available: {', '.join(PATTERNS)}")
	return PATTERNS[name].build(n)


# --- your own patterns, saved as JSON files ---

def save_pattern_file(path, name: str, state) -> None:
	Path(path).write_text(json.dumps({"name": name, "cube": to_text(state)}, indent=2) + "\n")


def load_pattern_file(path) -> tuple:
	"""(name, state) from a file written by save_pattern_file."""
	data = json.loads(Path(path).read_text())
	if not isinstance(data, dict) or "cube" not in data:
		raise ValueError(f"{path}: expected a JSON object with a \"cube\" field")
	return str(data.get("name", Path(path).stem)), from_text(data["cube"])


def resolve_start(spec: str, n: int = 3) -> np.ndarray:
	"""A starting state from a pattern name, a pattern file path, or cube text."""
	if spec in PATTERNS:
		return pattern_state(spec, n)
	if spec.endswith(".json") or Path(spec).is_file():
		return load_pattern_file(spec)[1]
	return from_text(spec)
