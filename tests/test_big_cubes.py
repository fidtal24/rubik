"""Cubes of any size N: moves, layers, notation, validation, view, game."""
import random

import numpy as np
import pytest

from rubik.core import (Cube, InvalidCubeError, Move, layer_moves, solved, to_standard_orientation,
						validate_state)
from rubik.core.notation import FACE_AXES, Face
from rubik.game import geometry
from rubik.game.state import GameState
from rubik.solvers import UnsupportedCubeSize, get_solver, solvers_for_size
from tests.test_game import physically_turned, sticker_map

SIZES = [2, 3, 4, 5, 6]


def scrambled(n, seed, length=30):
	rng = random.Random(seed)
	cube = Cube(size=n)
	cube.apply_all([rng.choice(layer_moves(n)) for _ in range(length)])
	return cube


def all_layer_moves(n):
	"""Every face, turn amount, single layer and wide move that fits on an n-cube."""
	moves = []
	for face in "FBUDLR":
		for suffix in ("", "'", "2"):
			moves += [f"{d}{face}{suffix}" if d > 1 else f"{face}{suffix}" for d in range(1, n + 1)]
			moves += [f"{w}{face}w{suffix}" for w in range(3, n + 1)] + ([f"{face}w{suffix}"] if n >= 2 else [])
	return moves


@pytest.mark.parametrize("n", SIZES)
def test_solved_cube_has_n_squared_of_each_color(n):
	state = solved(n)
	assert state.shape == (6, n, n)
	assert list(np.bincount(state.ravel())) == [n * n] * 6


@pytest.mark.parametrize("n", SIZES)
def test_every_layer_move_has_order_4_and_inverse_undoes_it(n):
	start = scrambled(n, 1)
	for text in all_layer_moves(n):
		move = Move.parse(text)
		cube = start.copy()
		cube.apply_all([move] * 4)
		assert cube == start, text
		cube.apply(move)
		cube.apply(move.inverse())
		assert cube == start, text


@pytest.mark.parametrize("n", SIZES)
def test_turning_every_layer_is_a_whole_cube_turn(n):
	start = scrambled(n, 2)
	for face in "FUR":
		layers = start.copy()
		layers.apply_all([f"{d}{face}" for d in range(1, n + 1)])
		whole = start.copy()
		whole.apply(face + "_")
		assert layers == whole


@pytest.mark.parametrize("n", [3, 4, 5])
def test_far_layer_is_the_opposite_face_turned_back(n):
	start = scrambled(n, 3)
	for face, opposite in (("R", "L"), ("U", "D"), ("F", "B")):
		a, b = start.copy(), start.copy()
		a.apply(f"{n}{face}")
		b.apply(opposite + "'")
		assert a == b


@pytest.mark.parametrize("n", [3, 4, 5, 6])
def test_wide_move_is_its_single_layers_together(n):
	start = scrambled(n, 4)
	for width in range(2, n + 1):
		a, b = start.copy(), start.copy()
		a.apply(f"{width}Rw")
		b.apply_all([f"{d}R" if d > 1 else "R" for d in range(1, width + 1)])
		assert a == b


@pytest.mark.parametrize("n", [2, 4, 5])
def test_moves_match_a_physical_rotation_in_the_view(n):
	cube = scrambled(n, 5)
	for text in all_layer_moves(n) + ["F_", "U'_", "R2_"]:
		move = Move.parse(text)
		expected = physically_turned(sticker_map(cube), move, n)
		after = cube.copy()
		after.apply(move)
		assert sticker_map(after) == expected, text


@pytest.mark.parametrize("n", SIZES)
def test_view_has_all_stickers_and_only_outside_cubies(n):
	positions = geometry.cubie_positions(n)
	assert len(positions) == n ** 3 - max(n - 2, 0) ** 3
	assert len(sticker_map(scrambled(n, 6))) == 6 * n * n


def test_layer_moves_lists_each_layer_once():
	assert len(layer_moves(3)) == 18  # 12 outer + 6 middle-slice quarter turns
	assert len(layer_moves(4)) == 24
	assert {str(m) for m in layer_moves(5)} >= {"2R", "3R", "2L'", "3U'"}


def test_moves_that_do_not_fit_are_rejected():
	with pytest.raises(ValueError, match="at least 4 layers"):
		Cube(size=3).apply("4R")
	with pytest.raises(ValueError):
		Cube(size=2).apply("3Rw")


@pytest.mark.parametrize("n", SIZES)
def test_scrambled_cubes_are_valid(n):
	validate_state(scrambled(n, 7).state)


@pytest.mark.parametrize("n", [2, 4, 5])
def test_malformed_big_cubes_are_rejected(n):
	state = np.array(solved(n))
	state[0, 0, 0] = 1
	with pytest.raises(InvalidCubeError, match=f"{n * n} times"):
		validate_state(state)
	state = np.array(solved(n))
	state[[0, 2]] = state[[2, 0]]  # the front and top swapped: corners become impossible
	with pytest.raises(InvalidCubeError):
		validate_state(state)


def test_even_cubes_have_no_fixed_centers():
	with pytest.raises(ValueError, match="no fixed center"):
		Cube(size=4).center(Face.F)


def test_only_middle_layer_moves_move_the_centers_of_an_odd_cube():
	cube = Cube(size=5)
	cube.apply_all("R U Fw 2R' Lw2")  # none of these turn the middle (3rd) layer
	assert [cube.center(f) for f in Face] == [solved(5)[f, 2, 2] for f in Face]
	cube.apply("3R")
	assert cube.center(Face.U) == solved(5)[Face.F, 2, 2]


def test_3x3_slice_moves_still_solve():
	cube = Cube()
	cube.apply_all("2R U 2F' R 2U2")
	solution = get_solver().solve(cube.state)
	check = Cube(to_standard_orientation(cube.state))
	check.apply_all(solution)
	assert check.is_solved()


def test_solvers_declare_their_sizes():
	assert solvers_for_size(3) == ["beginner"]
	assert solvers_for_size(4) == []
	with pytest.raises(UnsupportedCubeSize):
		get_solver().solve(solved(4))


@pytest.mark.parametrize("n", [2, 4, 5])
def test_game_plays_big_cubes(n):
	state = GameState(size=n, seconds_per_turn=0.01)
	state.scramble(15, random.Random(1))
	state.update(100)
	for _ in range(15):
		state.undo()
		state.update(100)
	assert state.cube.is_solved()
