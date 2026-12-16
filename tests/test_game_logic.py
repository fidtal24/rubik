"""Game logic that runs without a window: move parsing, the 3D sticker mapping, animation timing."""
import numpy as np
import pytest

import game
import patterns
import rubik as r
from tests.conftest import MOVES, SOLVED, replay, scrambled

WHOLE_CUBE_MOVES = [m + "_" for m in MOVES]


def sticker_map(cube3d):
	"""{(cubie position, outward normal): color} for every visible sticker in the 3D view."""
	stickers = {}
	for cube in cube3d.cubes:
		for face, color in enumerate(cube.colors):
			if color != game.BLACK:
				stickers[(tuple(cube.position), game.FACE_AXES[face])] = color
	return stickers


def physically_turned(stickers, move, cube3d):
	"""Turn the stickers of the moving sheet in 3D, the way a real cube turns."""
	face, is_prime, is_whole_cube = game.parse_move(move)
	moving = {tuple(c.position) for c in cube3d.cubes_in_move(face, is_whole_cube)}
	rotation = game.rotation_matrix(game.FACE_AXES[face], game.turn_angle(is_prime))

	def turn(vector):
		return tuple(int(round(v)) for v in rotation @ np.array(vector))

	return {((turn(pos), turn(normal)) if pos in moving else (pos, normal)): color
			for (pos, normal), color in stickers.items()}


def test_view_shows_all_54_stickers_of_the_model():
	cube3d = game.Rubik3D(scrambled(1)[0])
	stickers = sticker_map(cube3d)
	assert len(stickers) == 54
	assert sorted(np.bincount(list(stickers.values()))) == [9] * 6


@pytest.mark.parametrize("move", MOVES + WHOLE_CUBE_MOVES)
def test_each_move_matches_a_physical_rotation(move):
	cube3d = game.Rubik3D(scrambled(2)[0])
	expected = physically_turned(sticker_map(cube3d), move, cube3d)
	cube3d.apply_move(move)
	assert sticker_map(cube3d) == expected


@pytest.mark.parametrize("move", WHOLE_CUBE_MOVES)
def test_whole_cube_turn_four_times_is_identity(move):
	start = scrambled(4)[0]
	cube3d = game.Rubik3D(start)
	for _ in range(4):
		cube3d.apply_move(move)
	assert np.array_equal(cube3d.rubik.cube, start)


@pytest.mark.parametrize("move, expected", [
	("F", (r.F, False, False)), ("R'", (r.R, True, False)),
	("U_", (r.U, False, True)), ("L'_", (r.L, True, True)),
])
def test_parse_move(move, expected):
	assert game.parse_move(move) == expected


@pytest.mark.parametrize("bad", ["F2", "X_", "_", "F'_'"])
def test_parse_move_rejects_bad_moves(bad):
	with pytest.raises(ValueError):
		game.parse_move(bad)


def test_rotation_matrices_are_proper_rotations():
	for axis in game.FACE_AXES:
		for degrees in (-90, -33.3, 0, 45, 90):
			m = game.rotation_matrix(axis, degrees)
			assert np.allclose(m @ m.T, np.eye(3))
			assert np.isclose(np.linalg.det(m), 1)


def test_solve_from_the_game_works_after_whole_cube_turns():
	cube3d = game.Rubik3D(scrambled(6)[0])
	for move in ["U_", "R'_", "F_"]:
		cube3d.apply_move(move)
	for move in cube3d.get_instructions_to_solve():
		cube3d.apply_move(move)
	solved = cube3d.rubik.cube
	for face in range(6):
		assert len(set(solved[face].ravel())) == 1


def test_game_does_not_change_shared_patterns():
	checker_board = patterns.CHECKER_BOARD.copy()
	cube3d = game.Rubik3D(patterns.CHECKER_BOARD)
	cube3d.apply_move("R")
	cube3d.apply_move("U_")
	assert np.array_equal(patterns.CHECKER_BOARD, checker_board)
	assert np.array_equal(patterns.DEFAULT, SOLVED)


class TestAnimator:
	def test_moves_finish_after_their_time_not_their_frame_count(self):
		cube3d = game.Rubik3D(SOLVED)
		animator = game.MoveAnimator(cube3d, seconds_per_turn=0.5)
		animator.push(["R", "U"])
		animator.update(0.25)
		degrees, axis, moving = animator.current_turn()
		assert degrees == pytest.approx(-45) and axis == game.FACE_AXES[r.R] and len(moving) == 9
		assert np.array_equal(cube3d.rubik.cube, SOLVED)  # model changes only when a turn ends
		animator.update(0.5)  # finishes R and is halfway through U
		assert np.array_equal(cube3d.rubik.cube, replay(SOLVED, ["R"]))
		assert animator.current_turn()[0] == pytest.approx(-45)
		animator.update(10)
		assert not animator.busy
		assert np.array_equal(cube3d.rubik.cube, replay(SOLVED, ["R", "U"]))

	def test_a_long_frame_can_finish_several_moves(self):
		cube3d = game.Rubik3D(SOLVED)
		animator = game.MoveAnimator(cube3d, seconds_per_turn=0.1)
		animator.push(["F", "F", "F", "F'"])
		animator.update(0.35)
		assert np.array_equal(cube3d.rubik.cube, replay(SOLVED, ["F", "F", "F"]))

	def test_bad_moves_are_rejected_when_queued(self):
		animator = game.MoveAnimator(game.Rubik3D(SOLVED))
		with pytest.raises(ValueError):
			animator.push(["R", "Q"])
		assert not animator.busy
