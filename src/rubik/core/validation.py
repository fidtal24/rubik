"""Checking that a cube state is well formed."""
import numpy as np

from rubik.core.cube import CORNERS, EDGES, MIDDLE, Cube
from rubik.core.notation import OPPOSITE_COLOR, STANDARD_SCHEME, Color, Face


class InvalidCubeError(ValueError):
	"""The cube state is malformed: wrong shape, colors, centers or pieces."""


class UnsolvableCubeError(InvalidCubeError):
	"""The cube looks well formed but cannot be solved (e.g. a flipped edge or twisted corner)."""


def to_standard_orientation(state) -> np.ndarray:
	"""Return a copy of state turned as a whole so that orange is in front and white is up."""
	cube = Cube(state)
	cube.bring_face_to_front(Color.ORANGE, Color.WHITE, Face.U)
	return np.array(cube.state)


def validate_state(state, name: str = "cube") -> np.ndarray:
	"""Check that state is a well-formed cube and return it in the standard orientation.

	Checks shape, colors, centers and that every edge and corner piece exists exactly once.
	Twisted corners, flipped edges and swapped pieces pass this check; solvers catch those
	(the beginner solver with its move cap and by verifying its result).
	"""
	arr = np.asarray(state)
	if arr.shape != (6, 3, 3):
		raise InvalidCubeError(f"{name}: expected shape (6, 3, 3), got {arr.shape}")
	if not np.issubdtype(arr.dtype, np.integer) or arr.min() < 0 or arr.max() > 5:
		raise InvalidCubeError(f"{name}: colors must be integers 0..5")
	counts = np.bincount(arr.ravel(), minlength=6)
	if list(counts) != [9] * 6:
		raise InvalidCubeError(f"{name}: each color must appear 9 times, got counts {list(counts)}")
	centers = [Color(int(c)) for c in arr[:, MIDDLE, MIDDLE]]
	if sorted(centers) != list(Color):
		raise InvalidCubeError(f"{name}: the 6 centers must all have different colors")
	for face, opposite_face in ((Face.F, Face.B), (Face.U, Face.D), (Face.L, Face.R)):
		if OPPOSITE_COLOR[centers[face]] != centers[opposite_face]:
			raise InvalidCubeError(f"{name}: centers of opposite faces have the wrong colors")

	standard = to_standard_orientation(arr)
	if tuple(standard[:, MIDDLE, MIDDLE]) != STANDARD_SCHEME:
		raise InvalidCubeError(f"{name}: the centers are a mirror image of a real cube")

	for kind, pieces, expected in (("edge", EDGES, 12), ("corner", CORNERS, 8)):
		seen = set()
		for piece in pieces:
			colors = [Color(int(standard[tuple(sticker)])) for sticker in piece]
			if any(OPPOSITE_COLOR[a] == b or a == b for i, a in enumerate(colors) for b in colors[i + 1:]):
				raise InvalidCubeError(f"{name}: impossible {kind} with colors {[c.name for c in colors]}")
			seen.add(frozenset(colors))
		if len(seen) != expected:
			raise InvalidCubeError(f"{name}: some {kind} pieces are duplicated or missing")

	return standard
