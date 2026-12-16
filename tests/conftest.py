import os
import random

import numpy as np
import pytest

# let pygame import without a display (CI, headless runs).
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

from rubik.core import QUARTER_TURNS, Cube, Move  # noqa: E402
from rubik.core.patterns import SOLVED as _SOLVED  # noqa: E402

MOVES = [str(move) for move in QUARTER_TURNS]
SOLVED = np.array(_SOLVED)


def inverse(move: str) -> str:
	return str(Move.parse(move).inverse())


def scrambled(seed: int, length: int = 25):
	"""(state, moves) for a reproducible random scramble of a solved cube."""
	rng = random.Random(seed)
	moves = [rng.choice(MOVES) for _ in range(length)]
	cube = Cube()
	cube.apply_all(moves)
	return np.array(cube.state), moves


def replay(state, moves) -> np.ndarray:
	cube = Cube(state)
	cube.apply_all(moves)
	return np.array(cube.state)


def is_solved(state) -> bool:
	return Cube(state).is_solved()


@pytest.fixture
def solved():
	return SOLVED.copy()
