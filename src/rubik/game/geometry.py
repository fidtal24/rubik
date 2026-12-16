"""3D layout of the visible cubies and which model sticker each cubie face shows. No OpenGL here.

Positions use rubik.core.geometry's doubled integer coordinates: for N = 3 they are -2, 0, 2.
"""
from functools import lru_cache

import numpy as np

from rubik.core import geometry as core_geometry
from rubik.core.cube import Cube
from rubik.core.notation import FACE_AXES, Face, Move


@lru_cache(maxsize=None)
def cubie_positions(n: int) -> tuple:
	"""Centers of the cubies on the outside of an n x n x n cube (the inside ones are never seen)."""
	coords = core_geometry.coordinates(n)
	return tuple((x, y, z) for z in coords for y in coords for x in coords
				 if max(abs(x), abs(y), abs(z)) == n - 1)


def is_on_face(n: int, position, face: Face) -> bool:
	return int(np.dot(position, FACE_AXES[face])) == n - 1


def sticker_index(n: int, position, face: Face):
	"""[face, row, col] in the model for the sticker on this cubie's face, or None if inside."""
	if not is_on_face(n, position, face):
		return None
	return core_geometry.sticker_at(n, position, FACE_AXES[face])


def cubie_colors(cube: Cube, position) -> list:
	"""The color of each face (F, B, U, D, L, R) of the cubie at position; None where unstickered."""
	colors = []
	for face in Face:
		index = sticker_index(cube.size, position, face)
		colors.append(None if index is None else int(cube.get_val(*index)))
	return colors


def turns_with(move: Move, position, n: int) -> bool:
	"""Whether the cubie at position turns during this move."""
	return core_geometry.layer_depth(n, position, move.face) in move.layers(n)


def turn_degrees(move: Move) -> int:
	"""Total angle about the face's outward normal: clockwise (seen from the face) is negative."""
	return {1: -90, 2: -180, 3: 90}[move.turns]


def rotation_matrix(axis, degrees: float) -> np.ndarray:
	"""Right-handed rotation about a unit axis (Rodrigues' formula)."""
	x, y, z = axis
	theta = np.radians(degrees)
	c, s = np.cos(theta), np.sin(theta)
	k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
	return c * np.eye(3) + (1 - c) * np.outer(axis, axis) + s * k
