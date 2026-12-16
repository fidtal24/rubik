import numpy as np
import pytest
from hypothesis import given, strategies as st

from rubik.core import Cube
from rubik.core import cube as cube_module
from rubik.core.notation import Color, Face
from rubik.core.patterns import CHECKER_BOARD, SOLVED as SHARED_SOLVED
from tests.conftest import MOVES, SOLVED, inverse, is_solved, replay

ALL_MOVES = MOVES + [f + "2" for f in "FBUDLR"]
WHOLE_CUBE_MOVES = [m + "_" for m in ALL_MOVES]


@pytest.mark.parametrize("move", MOVES)
def test_four_quarter_turns_are_identity(move):
	assert np.array_equal(replay(SOLVED, [move] * 4), SOLVED)


@pytest.mark.parametrize("move", MOVES)
def test_move_then_inverse_is_identity(move):
	assert np.array_equal(replay(SOLVED, [move, inverse(move)]), SOLVED)


@pytest.mark.parametrize("face", "FBUDLR")
def test_half_turn_is_two_quarter_turns(face):
	start = replay(SOLVED, ["R", "U", "F'", "L"])
	assert np.array_equal(replay(start, [face + "2"]), replay(start, [face, face]))


@pytest.mark.parametrize("move", MOVES)
def test_move_permutes_stickers_and_keeps_centers(move):
	after = replay(SOLVED, [move])
	assert list(np.bincount(after.ravel())) == [9] * 6
	assert np.array_equal(after[:, 1, 1], SOLVED[:, 1, 1])
	assert not np.array_equal(after, SOLVED)


def test_known_cycle_sexy_move_has_order_6():
	assert np.array_equal(replay(SOLVED, ["R", "U", "R'", "U'"] * 6), SOLVED)


def test_known_cycle_r_u_has_order_105():
	assert np.array_equal(replay(SOLVED, ["R", "U"] * 105), SOLVED)
	assert not np.array_equal(replay(SOLVED, ["R", "U"] * 35), SOLVED)


@given(st.lists(st.sampled_from(ALL_MOVES + WHOLE_CUBE_MOVES), max_size=30))
def test_sequence_then_reversed_inverse_is_identity(moves):
	undo = [inverse(m) for m in reversed(moves)]
	assert np.array_equal(replay(SOLVED, moves + undo), SOLVED)


@pytest.mark.parametrize("move", WHOLE_CUBE_MOVES)
def test_whole_cube_turns_keep_a_solved_cube_solved(move):
	assert is_solved(replay(SOLVED, [move]))


@pytest.mark.parametrize("move, front, right", [
	("F_", Color.ORANGE, Color.WHITE), ("U_", Color.GREEN, Color.RED), ("L'_", Color.YELLOW, Color.GREEN),
])
def test_whole_cube_turn_brings_the_expected_faces(move, front, right):
	cube = Cube()
	cube.apply(move)
	assert (cube.center(Face.F), cube.center(Face.R)) == (front, right)


def test_cube_copies_its_input_and_state_is_read_only():
	state = SOLVED.copy()
	cube = Cube(state)
	cube.apply("R")
	assert np.array_equal(state, SOLVED)
	with pytest.raises(ValueError):
		cube.state[0, 0, 0] = 1


def test_shared_patterns_are_read_only_and_unchanged():
	Cube(SHARED_SOLVED).apply_all("R U F'")
	Cube(CHECKER_BOARD).apply_all("R U F'")
	assert np.array_equal(SHARED_SOLVED, SOLVED)
	with pytest.raises(ValueError):
		SHARED_SOLVED[0, 0, 0] = 1


def test_wrong_shape_is_rejected():
	with pytest.raises(ValueError):
		Cube(np.zeros((6, 3)))


@pytest.mark.parametrize("index", range(len(cube_module.CORNERS)))
def test_corner_table_has_three_distinct_faces_and_no_shared_stickers(index):
	stickers = [tuple(s) for s in cube_module.CORNERS[index]]
	assert len({s[0] for s in stickers}) == 3
	others = {tuple(s) for i, c in enumerate(cube_module.CORNERS) if i != index for s in c}
	assert not set(stickers) & others


ADJACENT_PAIRS = [(f, r) for f in Color for r in Color
				  if r != f and {f, r} not in ({0, 1}, {2, 3}, {4, 5})]


@pytest.mark.parametrize("front, right", ADJACENT_PAIRS)
def test_bring_face_to_front_keeps_the_cube_solved(front, right):
	cube = Cube()
	cube.bring_face_to_front(front, right)
	assert cube.center(Face.F) == front and cube.center(Face.R) == right
	assert cube.is_solved()
	assert cube.face_of(front) == Face.F
