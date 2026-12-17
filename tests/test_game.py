"""Game logic that runs without a window: geometry, game state, keyboard input."""
import random

import numpy as np
import pygame
import pytest

from rubik.core import Cube, Move
from rubik.core.notation import FACE_AXES, Face
from rubik.core.patterns import CHECKER_BOARD
from rubik.game import geometry
from rubik.game.app import handle_key
from rubik.game.input import KeyboardInput
from rubik.game.state import GameState
from tests.conftest import MOVES, SOLVED, is_solved, replay, scrambled

ALL_MOVES = MOVES + [f + "2" for f in "FBUDLR"]
WHOLE_CUBE_MOVES = [m + "_" for m in ALL_MOVES]


def sticker_map(cube: Cube):
	"""{(cubie position, outward normal): color} for every visible sticker in the 3D view."""
	stickers = {}
	for position in geometry.cubie_positions(cube.size):
		for face, color in zip(Face, geometry.cubie_colors(cube, position)):
			if color is not None:
				stickers[(position, FACE_AXES[face])] = color
	return stickers


def physically_turned(stickers, move: Move, n: int = 3):
	"""Turn the stickers of the moving layers in 3D, the way a real cube turns."""
	rotation = geometry.rotation_matrix(FACE_AXES[move.face], geometry.turn_degrees(move))

	def turn(vector):
		return tuple(int(round(v)) for v in rotation @ np.array(vector))

	return {((turn(pos), turn(normal)) if geometry.turns_with(move, pos, n) else (pos, normal)): color
			for (pos, normal), color in stickers.items()}


def test_view_shows_all_54_stickers_of_the_model():
	stickers = sticker_map(Cube(scrambled(1)[0]))
	assert len(stickers) == 54
	assert sorted(np.bincount(list(stickers.values()))) == [9] * 6


def test_every_model_sticker_appears_exactly_once():
	indices = [geometry.sticker_index(3, p, f) for p in geometry.cubie_positions(3) for f in Face]
	indices = [i for i in indices if i is not None]
	assert len(indices) == len(set(indices)) == 54


@pytest.mark.parametrize("move", ALL_MOVES + WHOLE_CUBE_MOVES)
def test_each_move_matches_a_physical_rotation(move):
	cube = Cube(scrambled(2)[0])
	expected = physically_turned(sticker_map(cube), Move.parse(move))
	cube.apply(move)
	assert sticker_map(cube) == expected


def test_rotation_matrices_are_proper_rotations():
	for axis in FACE_AXES.values():
		for degrees in (-180, -90, -33.3, 0, 45, 90):
			m = geometry.rotation_matrix(axis, degrees)
			assert np.allclose(m @ m.T, np.eye(3))
			assert np.isclose(np.linalg.det(m), 1)


class TestGameState:
	def test_moves_finish_after_their_time_not_their_frame_count(self):
		state = GameState(SOLVED, seconds_per_turn=0.5)
		state.push("R U")
		state.update(0.25)
		assert state.current == Move.parse("R") and state.progress == pytest.approx(0.5)
		assert state.cube.is_solved()  # the cube changes only when a turn ends
		state.update(0.5)  # finishes R and is halfway through U
		assert np.array_equal(state.cube.state, replay(SOLVED, ["R"]))
		assert state.current == Move.parse("U") and state.progress == pytest.approx(0.5)
		state.update(10)
		assert not state.busy
		assert np.array_equal(state.cube.state, replay(SOLVED, ["R", "U"]))

	def test_a_long_frame_can_finish_several_moves(self):
		state = GameState(SOLVED, seconds_per_turn=0.1)
		state.push("F F F F'")
		state.update(0.35)
		assert np.array_equal(state.cube.state, replay(SOLVED, ["F", "F", "F"]))

	def test_bad_moves_are_rejected_when_queued(self):
		state = GameState(SOLVED)
		with pytest.raises(ValueError):
			state.push(["R", "Q"])
		assert not state.busy

	def test_undo_reverses_moves_one_at_a_time(self):
		state = GameState(SOLVED)
		state.push("R U2 F_")
		state.update(10)
		for _ in range(3):
			assert state.undo()
			assert not state.undo()  # busy while the undo animates
			state.update(10)
		assert state.cube.is_solved() and state.history == []
		assert not state.undo()

	def test_solve_works_after_whole_cube_turns(self):
		state = GameState(scrambled(6)[0])
		state.push("U_ R'_ F_")
		state.update(10)
		assert state.solve()
		state.update(1000)
		assert state.cube.is_solved()

	def test_solve_waits_until_nothing_is_moving(self):
		state = GameState(SOLVED)
		state.push("R")
		assert not state.solve()

	def test_scramble_is_reproducible(self):
		a, b = GameState(SOLVED), GameState(SOLVED)
		a.scramble(15, random.Random(3))
		b.scramble(15, random.Random(3))
		assert list(a.queue) == list(b.queue) and len(a.queue) == 15

	def test_speed_is_clamped(self):
		state = GameState(SOLVED)
		for _ in range(20):
			state.change_speed(0.5)
		assert state.seconds_per_turn == pytest.approx(0.05)

	def test_game_does_not_change_shared_patterns(self):
		checker_board = CHECKER_BOARD.copy()
		state = GameState(CHECKER_BOARD)
		state.push("R U_")
		state.update(10)
		assert np.array_equal(CHECKER_BOARD, checker_board)


@pytest.mark.parametrize("keys, mod, expected", [
	([pygame.K_f], 0, "F"),
	([pygame.K_r], pygame.KMOD_LSHIFT, "R'"),
	([pygame.K_u], pygame.KMOD_LCTRL, "U_"),
	([pygame.K_l], pygame.KMOD_SHIFT | pygame.KMOD_CTRL, "L'_"),
	([pygame.K_2, pygame.K_r], 0, "2R"),
	([pygame.K_r], pygame.KMOD_LALT, "Rw"),
	([pygame.K_3, pygame.K_r], pygame.KMOD_LALT | pygame.KMOD_SHIFT, "3Rw'"),
	([pygame.K_4, pygame.K_r], 0, None),  # no 4th layer on a 3x3
	([pygame.K_2, pygame.K_m, pygame.K_r], 0, "R"),  # another key cancels the layer
	([pygame.K_LEFT], 0, "U_"),
	([pygame.K_RIGHT], 0, "U'_"),
	([pygame.K_UP], 0, "R_"),
	([pygame.K_DOWN], 0, "R'_"),
	([pygame.K_RIGHT], pygame.KMOD_SHIFT, "F_"),
	([pygame.K_LEFT], pygame.KMOD_SHIFT, "F'_"),
	([pygame.K_s], 0, "solve"),
	([pygame.K_z], 0, "undo"),
	([pygame.K_ESCAPE], 0, "quit"),
	([pygame.K_q], 0, None),
])
def test_keys(keys, mod, expected):
	keyboard = KeyboardInput()
	result = [keyboard.action(key, mod, size=3) for key in keys][-1]
	if isinstance(expected, str) and expected[0] in "FBUDLR234":
		expected = Move.parse(expected)
	assert result == expected


def test_handle_key_drives_the_game():
	state = GameState(SOLVED, seconds_per_turn=0.1)
	keyboard = KeyboardInput()
	assert handle_key(state, keyboard, pygame.K_r, 0)
	state.update(1)
	assert handle_key(state, keyboard, pygame.K_z, 0)
	state.update(1)
	assert is_solved(state.cube.state)
	assert not handle_key(state, keyboard, pygame.K_ESCAPE, 0)


def test_solve_key_on_a_cube_without_a_solver_does_not_crash(capsys):
	state = GameState(size=4)
	state.push("Rw U")
	state.update(10)
	assert handle_key(state, KeyboardInput(), pygame.K_s, 0)
	assert "only solves 3x3" in capsys.readouterr().out
