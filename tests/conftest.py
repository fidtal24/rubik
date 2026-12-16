import os
import random

import numpy as np
import pytest

# let pygame import without a display (CI, headless runs).
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import patterns  # noqa: E402
import rubik as r  # noqa: E402

MOVES = list(r.VALID_MOVES)
SOLVED = np.array(patterns.DEFAULT)


def inverse(move: str) -> str:
	return move[0] if move.endswith("'") else move + "'"


def scrambled(seed: int, length: int = 25):
	"""(state, moves) for a reproducible random scramble of a solved cube."""
	rng = random.Random(seed)
	moves = [rng.choice(MOVES) for _ in range(length)]
	cube = r.Rubik(SOLVED)
	cube.play(moves)
	return cube.cube, moves


def replay(state, moves) -> np.ndarray:
	cube = r.Rubik(state)
	cube.play(moves)
	return cube.cube


@pytest.fixture
def solved():
	return SOLVED.copy()
