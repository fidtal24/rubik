"""The interface every solving method implements."""
from typing import Protocol

import numpy as np

from rubik.core.notation import Move
from rubik.core.patterns import SOLVED


class UnsupportedCubeSize(ValueError):
	"""The solver cannot solve cubes of this size."""


def cube_size(state) -> int:
	return int(np.asarray(state).shape[-1])


class Solver(Protocol):
	name: str
	sizes: tuple  # the cube sizes (N) it can solve

	def solve(self, start, dest=SOLVED) -> list[Move]:
		"""Moves that take start to dest, named relative to the standard orientation
		(orange front, white up). Raises InvalidCubeError / UnsolvableCubeError."""
		...
