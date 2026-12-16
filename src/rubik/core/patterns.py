"""Named cube states. They are read-only: Cube copies them before changing anything."""
import numpy as np

from rubik.core.notation import STANDARD_SCHEME, Color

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

for _pattern in (SOLVED, CHECKER_BOARD):
	_pattern.setflags(write=False)
