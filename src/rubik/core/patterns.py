"""Named cube states. They are read-only: Cube copies them before changing anything."""
import numpy as np

from rubik.core.notation import STANDARD_SCHEME, Color

O, R, W, Y, B, G = (int(c) for c in Color)

SOLVED = np.array([np.full((3, 3), int(color)) for color in STANDARD_SCHEME])

CHECKER_BOARD = np.array([[[O, R, O], [R, O, R], [O, R, O]],
						  [[R, O, R], [O, R, O], [R, O, R]],
						  [[W, Y, W], [Y, W, Y], [W, Y, W]],
						  [[Y, W, Y], [W, Y, W], [Y, W, Y]],
						  [[B, G, B], [G, B, G], [B, G, B]],
						  [[G, B, G], [B, G, B], [G, B, G]]])

for _pattern in (SOLVED, CHECKER_BOARD):
	_pattern.setflags(write=False)
