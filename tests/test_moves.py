import numpy as np
import pytest
from hypothesis import given, strategies as st

import patterns
import rubik as r
from tests.conftest import MOVES, SOLVED, inverse, replay


@pytest.mark.parametrize("move", MOVES)
def test_four_turns_are_identity(move):
	assert np.array_equal(replay(SOLVED, [move] * 4), SOLVED)


@pytest.mark.parametrize("move", MOVES)
def test_move_then_inverse_is_identity(move):
	assert np.array_equal(replay(SOLVED, [move, inverse(move)]), SOLVED)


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


@given(st.lists(st.sampled_from(MOVES), max_size=30))
def test_sequence_then_reversed_inverse_is_identity(moves):
	undo = [inverse(m) for m in reversed(moves)]
	assert np.array_equal(replay(SOLVED, moves + undo), SOLVED)


@pytest.mark.parametrize("bad_move", ["F2", "X", "f", "F_", "", "F''"])
def test_invalid_move_is_rejected(bad_move):
	with pytest.raises(ValueError):
		r.Rubik(SOLVED).rot(bad_move)


def test_rubik_copies_its_input():
	state = SOLVED.copy()
	cube = r.Rubik(state)
	cube.rot("R")
	assert np.array_equal(state, SOLVED)


def test_shared_patterns_are_read_only_and_unchanged():
	cube = r.Rubik(patterns.DEFAULT)
	cube.play(["R", "U", "F'"])
	assert np.array_equal(patterns.DEFAULT, SOLVED)
	with pytest.raises(ValueError):
		patterns.DEFAULT[0, 0, 0] = 1


@pytest.mark.parametrize("index", range(len(r.CORNERS)))
def test_corner_table_has_three_distinct_faces_and_no_shared_stickers(index):
	stickers = [tuple(s) for s in r.CORNERS[index]]
	assert len({s[0] for s in stickers}) == 3
	others = {tuple(s) for i, c in enumerate(r.CORNERS) if i != index for s in c}
	assert not set(stickers) & others


@pytest.mark.parametrize("front", range(6))
@pytest.mark.parametrize("right", range(6))
def test_bring_face_to_front_keeps_the_cube_solved(front, right):
	opposite = {0: 1, 1: 0, 2: 3, 3: 2, 4: 5, 5: 4}
	if right == front or right == opposite[front]:
		pytest.skip("right face must be adjacent to the front")
	cube = r.Rubik(SOLVED)
	cube.bring_face_to_front(front, right)
	assert cube.cube[r.F, 1, 1] == front and cube.cube[r.R, 1, 1] == right
	for face in range(6):
		assert len(set(cube.cube[face].ravel())) == 1
