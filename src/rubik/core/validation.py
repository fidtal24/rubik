"""Checking that a cube state is well formed."""
import numpy as np

from rubik.core.cube import EDGES, Cube, corner_stickers
from rubik.core.notation import OPPOSITE_COLOR, STANDARD_SCHEME, Color, Face


class InvalidCubeError(ValueError):
	"""The cube state is malformed: wrong shape, colors, centers or pieces."""


class UnsolvableCubeError(InvalidCubeError):
	"""The cube looks well formed but cannot be solved (e.g. a flipped edge or twisted corner)."""


def to_standard_orientation(state) -> np.ndarray:
	"""Return a copy of state turned as a whole so that orange is in front and white is up.
	Odd sizes only: even cubes have no fixed centers to tell the orientation."""
	cube = Cube(state)
	cube.bring_face_to_front(Color.ORANGE, Color.WHITE, Face.U)
	return np.array(cube.state)


def validate_state(state, name: str = "cube") -> np.ndarray:
	"""Check that state is a well-formed cube; return it in the standard orientation (odd sizes)
	or unchanged (even sizes).

	Checks shape, colors and counts for every size; centers for odd sizes; that the 8 corner
	pieces are all different and possible for every size; and every edge piece for 3x3.
	Twisted corners, flipped edges and swapped pieces pass this check; solvers catch those
	(the beginner solver with its move cap and by verifying its result).
	"""
	arr = np.asarray(state)
	if arr.ndim != 3 or arr.shape[0] != 6 or arr.shape[1] != arr.shape[2] or arr.shape[1] < 2:
		raise InvalidCubeError(f"{name}: expected shape (6, N, N) with N >= 2, got {arr.shape}")
	n = arr.shape[1]
	if not np.issubdtype(arr.dtype, np.integer) or arr.min() < 0 or arr.max() > 5:
		raise InvalidCubeError(f"{name}: colors must be integers 0..5")
	counts = [int(c) for c in np.bincount(arr.ravel(), minlength=6)]
	if counts != [n * n] * 6:
		raise InvalidCubeError(f"{name}: each color must appear {n * n} times, got counts {counts}")

	if n % 2 == 1:
		middle = n // 2
		centers = [Color(int(c)) for c in arr[:, middle, middle]]
		if sorted(centers) != list(Color):
			raise InvalidCubeError(f"{name}: the 6 centers must all have different colors")
		for face, opposite_face in ((Face.F, Face.B), (Face.U, Face.D), (Face.L, Face.R)):
			if OPPOSITE_COLOR[centers[face]] != centers[opposite_face]:
				raise InvalidCubeError(f"{name}: centers of opposite faces have the wrong colors")
		standard = to_standard_orientation(arr)
		if tuple(standard[:, middle, middle]) != STANDARD_SCHEME:
			raise InvalidCubeError(f"{name}: the centers are a mirror image of a real cube")
	else:
		standard = np.array(arr)

	piece_kinds = [("edge", EDGES, 12)] if n == 3 else []
	piece_kinds.append(("corner", corner_stickers(n), 8))
	for kind, pieces, expected in piece_kinds:
		seen = set()
		for piece in pieces:
			colors = [Color(int(standard[tuple(sticker)])) for sticker in piece]
			if any(OPPOSITE_COLOR[a] == b or a == b for i, a in enumerate(colors) for b in colors[i + 1:]):
				raise InvalidCubeError(f"{name}: impossible {kind} with colors {[c.name for c in colors]}")
			seen.add(frozenset(colors))
		if len(seen) != expected:
			raise InvalidCubeError(f"{name}: some {kind} pieces are duplicated or missing")

	return standard
