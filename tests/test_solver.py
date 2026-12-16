import random

import numpy as np
import pytest

from rubik.core import Cube, InvalidCubeError, UnsolvableCubeError, to_standard_orientation, validate_state
from rubik.core import cube as r
from rubik.core.patterns import CHECKER_BOARD, SOLVED as SHARED_SOLVED
from rubik.solvers import BeginnerSolver, get_solver
from rubik.solvers.beginner import BeginnerRun
from tests.conftest import MOVES, SOLVED, replay, scrambled
from tests.states import STAGE_STATES, fault_test


def solve_and_check(start, dest=SOLVED):
	solution = BeginnerSolver().solve(start, dest)
	assert np.array_equal(replay(to_standard_orientation(start), solution), to_standard_orientation(dest))
	return solution


def test_solved_cube_needs_no_moves():
	assert BeginnerSolver().solve(SOLVED) == []


@pytest.mark.parametrize("move", MOVES)
def test_one_move_scrambles(move):
	solve_and_check(replay(SOLVED, [move]))


@pytest.mark.parametrize("seed", range(100))
def test_random_scrambles_solve_on_replay(seed):
	state, _ = scrambled(seed)
	solve_and_check(state)


@pytest.mark.slow
@pytest.mark.parametrize("seed", range(100, 1100))
def test_many_random_scrambles_solve_on_replay(seed):
	state, _ = scrambled(seed, length=random.Random(seed).choice([2, 5, 25, 100]))
	solve_and_check(state)


@pytest.mark.parametrize("stage", STAGE_STATES)
def test_hand_made_stage_states_solve(stage):
	solve_and_check(STAGE_STATES[stage])


def test_solve_to_checker_board():
	state, _ = scrambled(7)
	solve_and_check(state, CHECKER_BOARD)


@pytest.mark.parametrize("front, right", [(r.BLUE, r.WHITE), (r.YELLOW, r.GREEN), (r.RED, r.YELLOW)])
def test_cube_held_in_another_orientation_solves(front, right):
	state, _ = scrambled(3)
	turned = Cube(state)
	turned.bring_face_to_front(front, right)
	solve_and_check(turned.state)


def test_solver_does_not_change_its_inputs():
	state, _ = scrambled(11)
	start = state.copy()
	BeginnerSolver().solve(state)
	assert np.array_equal(state, start)
	assert np.array_equal(SHARED_SOLVED, SOLVED)


def test_solver_is_quiet_by_default(capsys):
	state, _ = scrambled(5)
	BeginnerSolver().solve(state)
	assert capsys.readouterr().out == ""


def test_observer_sees_every_stage():
	stages = []
	BeginnerSolver(observer=lambda stage, state: stages.append(stage)).solve(scrambled(9)[0])
	assert stages == ["start", "narkis", "bottom_x", "down_plus", "down_rectangle", "up_x",
					  "thick_plus", "twisted_corners", "final_run"]


def test_solver_registry():
	assert isinstance(get_solver("beginner"), BeginnerSolver)
	with pytest.raises(ValueError):
		get_solver("nope")


def test_shuffle_is_reproducible_with_a_seeded_rng():
	a = BeginnerRun(SOLVED).shuffle(15, random.Random(42))
	b = BeginnerRun(SOLVED).shuffle(15, random.Random(42))
	assert a == b and len(a) == 15


def test_thick_plus_stage_needs_at_most_four_passes():
	"""Guards the thick_plus edge-pair check: with the wrong pair check it needs up to 6 passes."""
	for seed in range(300):
		state, _ = scrambled(seed)
		solver = BeginnerRun(state)
		for stage in (solver.narkis, solver.bottom_x, solver.down_plus, solver.down_rectangle, solver.up_x):
			stage()
		checks = []
		count_check = solver.plused_edges
		solver.plused_edges = lambda: checks.append(1) or count_check()
		solver.thick_plus()
		assert len(checks) - 1 <= 4, f"seed {seed}"


# --- impossible cubes ---

def flipped_edge(state):
	state = state.copy()
	state[r.F, 0, 1], state[r.U, 2, 1] = state[r.U, 2, 1], state[r.F, 0, 1]
	return state


def twisted_corner(state):
	state = state.copy()
	a, b, c = state[r.F, 0, 0], state[r.U, 2, 0], state[r.L, 0, 2]
	state[r.F, 0, 0], state[r.U, 2, 0], state[r.L, 0, 2] = b, c, a
	return state


def swapped_corners(state):
	state = state.copy()
	for (p, q) in (((r.F, 0, 0), (r.F, 0, 2)), ((r.U, 2, 0), (r.U, 2, 2)), ((r.L, 0, 2), (r.R, 0, 0))):
		state[p], state[q] = state[q], state[p]
	return state


@pytest.mark.timeout(10)
@pytest.mark.parametrize("make_impossible", [flipped_edge, twisted_corner, swapped_corners])
@pytest.mark.parametrize("seed", range(15))
def test_impossible_cubes_raise_quickly(make_impossible, seed):
	state = make_impossible(SOLVED) if seed == 0 else make_impossible(scrambled(seed)[0])
	with pytest.raises(UnsolvableCubeError):
		BeginnerSolver().solve(state)


@pytest.mark.parametrize("state, message", [
	(np.zeros((6, 3)), "shape"),
	(np.full((6, 3, 3), 0.5), "integers"),
	(np.where(SOLVED == 0, 1, SOLVED), "9 times"),
	(SOLVED[[0, 1, 2, 3, 5, 4]], "mirror"),
	(fault_test, "duplicated or missing"),
])
def test_malformed_cubes_are_rejected(state, message):
	with pytest.raises(InvalidCubeError, match=message):
		validate_state(state)


def test_destination_is_validated_too():
	with pytest.raises(InvalidCubeError, match="destination"):
		BeginnerSolver().solve(SOLVED, np.zeros((6, 3, 3), dtype=int))
