"""The cube model: a (6, 3, 3) array of sticker colors, indexed [face, row, col].

Moves are applied as precomputed permutations of the 54 stickers. The permutations are built
once, at import, from the hand-written sticker cycles below (the original rotation code).
"""
from __future__ import annotations

from typing import Iterable, Union

import numpy as np

from rubik.core.notation import (FACE_AXES, FACE_LETTERS, Color, Face, Move, MoveLike,
								 parse_moves)
from rubik.core.patterns import SOLVED

# short names, used throughout the index tables and the beginner solver.
F, B, U, D, L, R = Face
ORANGE, RED, WHITE, YELLOW, BLUE, GREEN = Color

# directions
CW = 0
CCW = 1

# tile positions
FIRST = 0
MIDDLE = 1
LAST = 2
FIRST_2 = [FIRST, MIDDLE]
FIRST_2_FLIPPED = [MIDDLE, FIRST]
LAST_2 = [MIDDLE, LAST]
LAST_2_FLIPPED = [LAST, MIDDLE]
ALL = [FIRST, MIDDLE, LAST]
ALL_FLIPPED = [LAST, MIDDLE, FIRST]

# sheet sequences
SHEET_SEQ_CW  = [[FIRST, LAST_2_FLIPPED, LAST, FIRST_2], [FIRST_2, FIRST, LAST_2_FLIPPED, LAST]]
SHEET_SEQ_CCW = [[FIRST, FIRST_2, LAST, LAST_2_FLIPPED], [FIRST_2, LAST, LAST_2_FLIPPED, FIRST]]
SHEET_SEQ     = [SHEET_SEQ_CW, SHEET_SEQ_CCW]

# side sequences
SIDE_SEQ_F = [[[U, LAST, ALL_FLIPPED], [L, ALL, LAST], [D, FIRST, ALL], [R, ALL_FLIPPED, FIRST]],
			  [[R, ALL_FLIPPED, FIRST], [D, FIRST, ALL], [L, ALL, LAST], [U, LAST, ALL_FLIPPED]]]
SIDE_SEQ_B = [[[R, ALL_FLIPPED, LAST], [D, LAST, ALL], [L, ALL, FIRST], [U, FIRST, ALL_FLIPPED]],
			  [[L, ALL, FIRST], [D, LAST, ALL], [R, ALL_FLIPPED, LAST], [U, FIRST, ALL_FLIPPED]]]
SIDE_SEQ_U = [[[F, FIRST, ALL], [R, FIRST, ALL], [B, FIRST, ALL], [L, FIRST, ALL]],
			  [[L, FIRST, ALL], [B, FIRST, ALL], [R, FIRST, ALL], [F, FIRST, ALL]]]
SIDE_SEQ_D = [[[L, LAST, ALL], [B, LAST, ALL], [R, LAST, ALL], [F, LAST, ALL]],
			  [[F, LAST, ALL], [R, LAST, ALL], [B, LAST, ALL], [L, LAST, ALL]]]
SIDE_SEQ_L = [[[F, ALL, FIRST], [U, ALL, FIRST], [B, ALL_FLIPPED, LAST], [D, ALL, FIRST]],
			  [[D, ALL, FIRST], [B, ALL_FLIPPED, LAST], [U, ALL, FIRST], [F, ALL, FIRST]]]
SIDE_SEQ_R = [[[U, ALL, LAST], [F, ALL, LAST], [D, ALL, LAST], [B, ALL_FLIPPED, FIRST]],
			  [[B, ALL_FLIPPED, FIRST], [D, ALL, LAST], [F, ALL, LAST], [U, ALL, LAST]]]
SIDE_SEQ = [SIDE_SEQ_F, SIDE_SEQ_B, SIDE_SEQ_U, SIDE_SEQ_D, SIDE_SEQ_L, SIDE_SEQ_R]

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

# instructions_for_rotations:
EMPTY = [[], []]
F_B = [["U", "D'", "U", "D'"], [1, 0, 2, 3, 5, 4]]
F_U = [["U", "U", "R", "L'", "B", "B"], [3, 2, 0, 1, 4, 5]]
F_D = [["R'", "L", "D", "D", "B", "B"], [2, 3, 1, 0, 4, 5]]
F_L = [["U", "D'"], [5, 4, 2, 3, 0, 1]]
F_R = [["U'", "D"], [4, 5, 2, 3, 1, 0]]
U_L = [["U'", "F'", "B", "R'", "L'", "D'"], [0, 1, 5, 4, 2, 3]]
U_R = [["F", "B'", "R", "D", "U", "L"], [0, 1, 4, 5, 3, 2]]
U_D = [["U'", "F'", "B", "R'", "L'", "D'", "U'", "F'", "B", "R'", "L'", "D'"], [0, 1, 3, 2, 5, 4]]

#   [f-f], [f-b], [f-u], [f-d], [f-l], [f-r]
#   [b-f], [b-b], [b-u], [b-d], [b-l], [b-r]
#   [u-f], [u-b], [u-u], [u-d], [u-l], [u-r]
#   [d-f], [d-b], [d-u], [d-d], [d-l], [d-r]
#   [l-f], [l-b], [l-u], [l-d], [l-l], [l-r]
#   [r-f], [r-b], [r-u], [r-d], [r-l], [r-r]
ROTATIONS_OF_ORIENTATIONS = [
	[EMPTY, F_B,   F_U,   F_D,   F_L,   F_R  ],
	[F_B,   EMPTY, F_D,   F_U,   F_R,   F_L  ],
	[F_D,   F_U,   EMPTY, U_D,   U_L,   U_R  ],
	[F_U,   F_D,   U_D,   EMPTY, U_R,   U_L  ],
	[F_R,   F_L,   U_R,   U_L,   EMPTY, U_D  ],
	[F_L,   F_R,   U_L,   U_R,   U_D,   EMPTY]
]


# --- building the permutations (the original rotation code, run once on an index cube) ---

def _rot_sheet(state: np.ndarray, sheet: int, direction: int):
	"""Turn the 9 stickers of one face in place."""
	row_seq, col_seq = SHEET_SEQ[direction]
	temp = state[sheet, row_seq[0], col_seq[0]].copy()
	state[sheet, row_seq[0], col_seq[0]] = state[sheet, row_seq[1], col_seq[1]]
	state[sheet, row_seq[1], col_seq[1]] = state[sheet, row_seq[2], col_seq[2]]
	state[sheet, row_seq[2], col_seq[2]] = state[sheet, row_seq[3], col_seq[3]]
	state[sheet, row_seq[3], col_seq[3]] = temp


def _rot_side_rows(state: np.ndarray, side_seq):
	"""Cycle the 4 rows of 3 stickers around a turning face, in place."""
	temp = state[tuple(side_seq[0])].copy()
	state[tuple(side_seq[0])] = state[tuple(side_seq[1])]
	state[tuple(side_seq[1])] = state[tuple(side_seq[2])]
	state[tuple(side_seq[2])] = state[tuple(side_seq[3])]
	state[tuple(side_seq[3])] = temp


def _face_turn(state: np.ndarray, face: int, direction: int) -> np.ndarray:
	state = state.copy()
	_rot_side_rows(state, SIDE_SEQ[face][direction])
	_rot_sheet(state, face, direction)
	return state


def _reorient(state: np.ndarray, location: int, to: int) -> np.ndarray:
	"""Turn the whole cube so that the face at location moves to position to."""
	state = state.copy()
	instructions, faces_order = ROTATIONS_OF_ORIENTATIONS[location][to]
	for instruction in instructions:
		direction = CW if len(instruction) == 1 else CCW
		_rot_sheet(state, FACE_LETTERS.index(instruction[0]), direction)
	return state[faces_order] if faces_order else state


def _location_of_center(state: np.ndarray, value) -> int:
	locations = [face for face in range(6) if state[face, MIDDLE, MIDDLE] == value]
	if len(locations) != 1:
		raise ValueError(f"color {value} is not the center of exactly one face")
	return locations[0]


def _quarter_turn_matrix(axis, turns: int) -> np.ndarray:
	"""Integer rotation matrix: turns clockwise quarter turns seen looking down the axis."""
	x, y, z = axis
	cross = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
	quarter = np.outer(axis, axis) - cross  # -90 degrees about the axis (right-hand rule)
	return np.linalg.matrix_power(quarter, turns)


def _whole_cube_turn(state: np.ndarray, face: int, turns: int) -> np.ndarray:
	"""Turn the whole cube the way the given face turns."""
	back = _quarter_turn_matrix(FACE_AXES[Face(face)], turns).T  # where each position came from

	def center_brought_to(position: Face):
		source = tuple(int(v) for v in back @ np.array(FACE_AXES[position]))
		source_face = next(f for f in Face if FACE_AXES[f] == source)
		return state[source_face, MIDDLE, MIDDLE]

	front, right = center_brought_to(Face.F), center_brought_to(Face.R)
	state = _reorient(state, _location_of_center(state, front), F)
	return _reorient(state, _location_of_center(state, right), R)


_INDEX_CUBE = np.arange(54).reshape(6, 3, 3)


def _permutation(build) -> np.ndarray:
	return build(_INDEX_CUBE).reshape(-1)


def _compose(first: np.ndarray, second: np.ndarray) -> np.ndarray:
	"""The permutation of applying first, then second."""
	return first[second]


# FACE_TURN_PERMS[face][turns], WHOLE_CUBE_PERMS[face][turns] for turns 1..3; REORIENT_PERMS[location][to].
FACE_TURN_PERMS = []
WHOLE_CUBE_PERMS = []
for _face in Face:
	_cw = _permutation(lambda s: _face_turn(s, _face, CW))
	_ccw = _permutation(lambda s: _face_turn(s, _face, CCW))
	FACE_TURN_PERMS.append({1: _cw, 2: _compose(_cw, _cw), 3: _ccw})
	WHOLE_CUBE_PERMS.append({turns: _permutation(lambda s: _whole_cube_turn(s, _face, turns))
							 for turns in (1, 2, 3)})
REORIENT_PERMS = [[_permutation(lambda s: _reorient(s, location, to)) for to in Face] for location in Face]


class Cube:
	"""A cube state that moves can be applied to. The input array is always copied."""

	def __init__(self, state=None):
		state = np.array(SOLVED if state is None else state, copy=True)
		if state.shape != (6, 3, 3):
			raise ValueError(f"a cube state has shape (6, 3, 3), got {state.shape}")
		self._state = state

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

	def center(self, face: Face) -> Color:
		return Color(int(self._state[face, MIDDLE, MIDDLE]))

	def face_of(self, color: Color) -> Face:
		"""The face whose center has this color."""
		return Face(_location_of_center(self._state, color))

	def is_solved(self) -> bool:
		return all(len(np.unique(self._state[face])) == 1 for face in Face)

	def _permute(self, permutation: np.ndarray):
		self._state = self._state.reshape(-1)[permutation].reshape(6, 3, 3)

	def apply(self, move: MoveLike):
		move = Move.parse(move)
		perms = WHOLE_CUBE_PERMS if move.whole_cube else FACE_TURN_PERMS
		self._permute(perms[move.face][move.turns])

	def apply_all(self, moves: Union[str, Iterable[MoveLike]]):
		for move in parse_moves(moves):
			self.apply(move)

	def bring_face_to(self, color: Color, to: Face):
		"""Turn the whole cube so the face with this center color is at position to."""
		self._permute(REORIENT_PERMS[_location_of_center(self._state, color)][to])

	def bring_face_to_front(self, front_color: Color, ref_color: Color, ref_location: Face = R):
		"""Turn the whole cube: front_color to the front, then ref_color to ref_location."""
		self.bring_face_to(front_color, F)
		self.bring_face_to(ref_color, ref_location)
