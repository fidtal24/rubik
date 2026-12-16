"""Where each sticker of an N x N x N cube sits in 3D, and the sticker permutations of moves.

Coordinates are doubled so they stay integers for every N: a cubie center has coordinates in
{-(N-1), -(N-3), ..., N-1} (for N = 3: -2, 0, 2). x points right, y up, z towards the viewer.
A sticker is identified by its cubie's center and its outward normal.

Sticker [face, row, col] layout (looking at the face, row 0 at the top as printed):
	F: row from top (y), col from left (x)      B: row from top, col from the right of F's view
	U: row from back (z), col from left (x)     D: row from front (z), col from left (x)
	L: row from top, col from back (z)          R: row from top, col from front (z)
"""
from functools import lru_cache

import numpy as np

from rubik.core.notation import FACE_AXES, Face

Vector = tuple


def coordinates(n: int) -> list:
	return [2 * i - (n - 1) for i in range(n)]


def _ascending(n: int, v: int) -> int:
	return (v + (n - 1)) // 2


def _descending(n: int, v: int) -> int:
	return ((n - 1) - v) // 2


def sticker_at(n: int, position: Vector, normal: Vector):
	"""[face, row, col] of the sticker on the cubie at position facing normal."""
	x, y, z = position
	face = next(f for f in Face if FACE_AXES[f] == tuple(normal))
	a, d = (lambda v: _ascending(n, v)), (lambda v: _descending(n, v))
	row_col = {
		Face.F: (d(y), a(x)),
		Face.B: (d(y), d(x)),
		Face.U: (a(z), a(x)),
		Face.D: (d(z), a(x)),
		Face.L: (d(y), a(z)),
		Face.R: (d(y), d(z)),
	}[face]
	return (face, *row_col)


def sticker_position(n: int, face: Face, row: int, col: int):
	"""(cubie position, outward normal) of sticker [face, row, col]."""
	m = n - 1
	asc, desc = (lambda i: 2 * i - m), (lambda i: m - 2 * i)
	position = {
		Face.F: (asc(col), desc(row), m),
		Face.B: (desc(col), desc(row), -m),
		Face.U: (asc(col), m, asc(row)),
		Face.D: (asc(col), -m, desc(row)),
		Face.L: (-m, desc(row), asc(col)),
		Face.R: (m, desc(row), desc(col)),
	}[Face(face)]
	return position, FACE_AXES[Face(face)]


def layer_depth(n: int, position: Vector, face: Face) -> int:
	"""0 for the layer at the face, 1 for the next one in, ... n-1 for the opposite face's layer."""
	return ((n - 1) - int(np.dot(position, FACE_AXES[face]))) // 2


def quarter_turn_matrix(axis, turns: int) -> np.ndarray:
	"""Integer rotation: turns clockwise quarter turns, as seen looking at the face along axis."""
	x, y, z = axis
	cross = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
	quarter = np.outer(axis, axis) - cross  # -90 degrees about the axis (right-hand rule)
	return np.linalg.matrix_power(quarter, turns)


def _key(matrix: np.ndarray) -> tuple:
	return tuple(int(v) for v in np.asarray(matrix).ravel())


@lru_cache(maxsize=None)
def _permutation(n: int, matrix_key: tuple, axis_face, depths) -> np.ndarray:
	matrix = np.array(matrix_key).reshape(3, 3)
	back = matrix.T  # rotations are orthogonal: the inverse is the transpose
	permutation = np.arange(6 * n * n)
	for index in range(6 * n * n):
		face, rem = divmod(index, n * n)
		position, normal = sticker_position(n, Face(face), *divmod(rem, n))
		if axis_face is not None and layer_depth(n, position, axis_face) not in depths:
			continue
		source = sticker_at(n, tuple(back @ position), tuple(back @ np.array(normal)))
		permutation[index] = np.ravel_multi_index(source, (6, n, n))
	permutation.setflags(write=False)
	return permutation


@lru_cache(maxsize=None)
def layer_turn_permutation(n: int, face: Face, turns: int, depths: tuple) -> np.ndarray:
	"""Permutation p for turning the layers at the given depths (0 = the face's own layer):
	new_state.flat[i] = old_state.flat[p[i]]."""
	matrix = quarter_turn_matrix(FACE_AXES[Face(face)], turns)
	return _permutation(n, _key(matrix), Face(face), tuple(sorted(depths)))


def rotation_permutation(n: int, matrix) -> np.ndarray:
	"""Permutation for turning the whole cube by a rotation matrix."""
	return _permutation(n, _key(matrix), None, ())


def _all_rotations() -> list:
	"""The 24 rotations of a cube, identity first."""
	generators = [quarter_turn_matrix(FACE_AXES[Face.R], 1), quarter_turn_matrix(FACE_AXES[Face.U], 1)]
	found = {_key(np.eye(3, dtype=int)): np.eye(3, dtype=int)}
	frontier = list(found.values())
	while frontier:
		new = []
		for matrix in frontier:
			for generator in generators:
				product = generator @ matrix
				if _key(product) not in found:
					found[_key(product)] = product
					new.append(product)
		frontier = new
	return list(found.values())


ROTATIONS = _all_rotations()


def rotation_taking(pairs) -> np.ndarray:
	"""The whole-cube rotation that moves each face in pairs [(from_face, to_face), ...]
	to its target. Faces are moved physically: the face at from_face ends up at to_face."""
	for matrix in ROTATIONS:
		if all(tuple(matrix @ np.array(FACE_AXES[a])) == FACE_AXES[b] for a, b in pairs):
			return matrix
	raise ValueError(f"no rotation takes {pairs}")


@lru_cache(maxsize=None)
def reorientation_permutation(n: int, pairs: tuple) -> np.ndarray:
	"""Permutation of the whole-cube rotation_taking(pairs); pairs is ((from, to), ...)."""
	return rotation_permutation(n, rotation_taking(pairs))
