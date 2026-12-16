"""The interface every solving method implements."""
from typing import Protocol

from rubik.core.notation import Move
from rubik.core.patterns import SOLVED


class Solver(Protocol):
	name: str

	def solve(self, start, dest=SOLVED) -> list[Move]:
		"""Moves that take start to dest, named relative to the standard orientation
		(orange front, white up). Raises InvalidCubeError / UnsolvableCubeError."""
		...
