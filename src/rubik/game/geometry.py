"""3D layout of the 27 cubies and which model sticker each cubie face shows. No OpenGL here."""
import numpy as np

from rubik.core.cube import Cube
from rubik.core.notation import FACE_AXES, Face, Move

# cubie centers, x right, y up, z towards the viewer.
CUBIE_POSITIONS = [(x, y, z) for z in (-1, 0, 1) for y in (-1, 0, 1) for x in (-1, 0, 1)]

# for a sticker on a cubie at (x, y, z), its [row, col] on the face it belongs to.
_STICKER_ROW_COL = {
	Face.F: lambda x, y, z: (1 - y, x + 1),
	Face.B: lambda x, y, z: (1 - y, 1 - x),
	Face.U: lambda x, y, z: (z + 1, x + 1),
	Face.D: lambda x, y, z: (1 - z, x + 1),
	Face.L: lambda x, y, z: (1 - y, z + 1),
	Face.R: lambda x, y, z: (1 - y, 1 - z),
}


def is_on_face(position, face: Face) -> bool:
	return int(np.dot(position, FACE_AXES[face])) == 1


def sticker_index(position, face: Face):
	"""(face, row, col) in the model for the sticker on this cubie's face, or None if inside."""
	if not is_on_face(position, face):
		return None
	return (face, *_STICKER_ROW_COL[face](*position))


def cubie_colors(cube: Cube, position) -> list:
	"""The color of each face (F, B, U, D, L, R) of the cubie at position; None where unstickered."""
	colors = []
	for face in Face:
		index = sticker_index(position, face)
		colors.append(None if index is None else int(cube.get_val(*index)))
	return colors


def turns_with(move: Move, position) -> bool:
	"""Whether the cubie at position turns during this move."""
	return move.whole_cube or is_on_face(position, move.face)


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
