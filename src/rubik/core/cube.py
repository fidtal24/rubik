"""The cube model: an (6, N, N) array of sticker colors, indexed [face, row, col], for any N >= 2.

Moves are permutations of the stickers, generated from the 3D geometry in rubik.core.geometry
and cached per cube size.
"""
from __future__ import annotations

from typing import Iterable, Union

import numpy as np

from rubik.core import geometry
from rubik.core.notation import Color, Face, Move, MoveLike, parse_moves
from rubik.core.patterns import solved

# short names, used by the index tables below and the 3x3 beginner solver.
F, B, U, D, L, R = Face
ORANGE, RED, WHITE, YELLOW, BLUE, GREEN = Color

# --- 3x3 sticker positions, used by the beginner solver and by validation ---
FIRST = 0
MIDDLE = 1
LAST = 2
FIRST_2 = [FIRST, MIDDLE]

# corners: (relative to the orientation)
CORNERS = [
			[[F, FIRST, FIRST], [U, LAST, FIRST],  [L, FIRST, LAST]],
			[[F, FIRST, LAST],  [U, LAST, LAST],   [R, FIRST, FIRST]],
			[[F, LAST, LAST],   [D, FIRST, LAST],  [R, LAST, FIRST]],
			[[F, LAST, FIRST],  [D, FIRST, FIRST], [L, LAST, LAST]],

			[[B, FIRST, FIRST], [U, FIRST, LAST],  [R, FIRST, LAST]],
			[[B, FIRST, LAST],  [U, FIRST, FIRST], [L, FIRST, FIRST]],
			[[B, LAST, LAST],   [D, LAST, FIRST],  [L, LAST, FIRST]],
			[[B, LAST, FIRST],  [D, LAST, LAST],   [R, LAST, LAST]]
]

# edges: (relative to the orientation)
EDGES = [
		[[F, FIRST, MIDDLE], [U, LAST, MIDDLE]],
		[[F, MIDDLE, LAST],  [R, MIDDLE, FIRST]],
		[[F, LAST, MIDDLE],  [D, FIRST, MIDDLE]],
		[[F, MIDDLE, FIRST], [L, MIDDLE, LAST]],

		[[U, MIDDLE, FIRST], [L, FIRST, MIDDLE]],
		[[U, MIDDLE, LAST],  [R, FIRST, MIDDLE]],
		[[D, MIDDLE, LAST],  [R, LAST, MIDDLE]],
		[[D, MIDDLE, FIRST], [L, LAST, MIDDLE]],
		
		[[B, FIRST, MIDDLE], [U, FIRST, MIDDLE]],
		[[B, MIDDLE, LAST], [L, MIDDLE, FIRST]],
		[[B, LAST, MIDDLE], [D, LAST, MIDDLE]],
		[[B, MIDDLE, FIRST], [R, MIDDLE, LAST]]
]


def corner_stickers(n: int) -> list:
	"""The 8 corners as 3 [face, row, col] stickers each, in the same order as CORNERS."""
	last = n - 1
	return [[[face, last if row == LAST else row, last if col == LAST else col] for face, row, col in corner]
			for corner in CORNERS]


class Cube:
	"""A cube state that moves can be applied to. The input array is always copied."""

	def __init__(self, state=None, size: int = 3):
		state = np.array(solved(size) if state is None else state, copy=True)
		if state.ndim != 3 or state.shape[0] != 6 or state.shape[1] != state.shape[2] or state.shape[1] < 2:
			raise ValueError(f"a cube state has shape (6, N, N) with N >= 2, got {state.shape}")
		self._state = state

	@property
	def size(self) -> int:
		return self._state.shape[1]

	@property
	def state(self) -> np.ndarray:
		"""A read-only view of the stickers; use .copy() to change it."""
		view = self._state.view()
		view.flags.writeable = False
		return view

	def copy(self) -> "Cube":
		return Cube(self._state)

	def __eq__(self, other) -> bool:
		return isinstance(other, Cube) and np.array_equal(self._state, other._state)

	def get_val(self, face, row, col):
		return self._state[face, row, col]

	def _require_centers(self):
		if self.size % 2 == 0:
			raise ValueError(f"a {self.size}x{self.size} cube has no fixed center stickers")

	def center(self, face: Face) -> Color:
		"""The color of a face's center sticker (odd sizes only)."""
		self._require_centers()
		middle = self.size // 2
		return Color(int(self._state[face, middle, middle]))

	def face_of(self, color: Color) -> Face:
		"""The face whose center has this color (odd sizes only)."""
		self._require_centers()
		middle = self.size // 2
		faces = [face for face in Face if self._state[face, middle, middle] == color]
		if len(faces) != 1:
			raise ValueError(f"color {color} is not the center of exactly one face")
		return faces[0]

	def is_solved(self) -> bool:
		return all(len(np.unique(self._state[face])) == 1 for face in Face)

	def _permute(self, permutation: np.ndarray):
		self._state = self._state.reshape(-1)[permutation].reshape(self._state.shape)

	def apply(self, move: MoveLike):
		move = Move.parse(move)
		self._permute(geometry.layer_turn_permutation(self.size, move.face, move.turns, move.layers(self.size)))

	def apply_all(self, moves: Union[str, Iterable[MoveLike]]):
		for move in parse_moves(moves):
			self.apply(move)

	def rotate(self, matrix):
		"""Turn the whole cube by a rotation matrix (one of geometry.ROTATIONS)."""
		self._permute(geometry.rotation_permutation(self.size, matrix))

	def bring_face_to(self, color: Color, to: Face):
		"""Turn the whole cube so the face with this center color is at position to (odd sizes).
		Uses the smallest turn: none, a quarter turn, or a half turn about a vertical (or, for
		U and D, a left-right) axis."""
		location = self.face_of(color)
		candidates = [m for m in geometry.ROTATIONS
					  if tuple(m @ np.array(geometry.FACE_AXES[location])) == geometry.FACE_AXES[to]]
		self.rotate(min(candidates, key=lambda m: (3 - int(np.trace(m)), _not_about_vertical(m))))

	def bring_face_to_front(self, front_color: Color, ref_color: Color, ref_location: Face = R):
		"""Turn the whole cube: front_color to the front and ref_color to ref_location (odd sizes)."""
		pairs = ((self.face_of(front_color), F), (self.face_of(ref_color), Face(ref_location)))
		self._permute(geometry.reorientation_permutation(self.size, pairs))


def _not_about_vertical(matrix) -> bool:
	return tuple(matrix @ np.array(geometry.FACE_AXES[U])) != geometry.FACE_AXES[U]
