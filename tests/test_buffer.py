import numpy as np
import pytest
from hypothesis import given, settings, strategies as st

from rubik.solvers.buffer import InstructionsBuffer
from tests.conftest import SOLVED, replay

# moves in color letters, as the solver feeds them to the buffer (O = orange face, ...).
COLOR_MOVES = [c + s for c in "ORWYBG" for s in ("", "'")]


def buffered(moves):
	buffer = InstructionsBuffer()
	for move in moves:
		buffer.append(move)
	return buffer.get_instruction_list()


@pytest.mark.parametrize("moves, expected", [
	(["O'", "O'"], ["F'", "F'"]),  # regression: was cancelled as inverses (fixed in 847046b)
	(["O", "O'"], []),
	(["O'", "O"], []),
	(["O", "O", "O"], ["F'"]),
	(["O'", "O'", "O'"], ["F"]),
	(["O", "O", "O", "O"], []),
	(["W", "O", "O'", "W'"], []),
	(["O", "R"], ["F", "B"]),
])
def test_simplification_cases(moves, expected):
	assert buffered(moves) == expected


@settings(max_examples=300)
@given(st.lists(st.sampled_from(COLOR_MOVES), max_size=25))
def test_simplified_moves_have_the_same_effect_and_are_not_longer(moves):
	raw = [InstructionsBuffer().make_instruction_relative(m) for m in moves]
	simplified = buffered(moves)
	assert len(simplified) <= len(moves)
	assert np.array_equal(replay(SOLVED, simplified), replay(SOLVED, raw))
