import numpy as np
import pytest

from rubik.core import (CHECKER_BOARD, PATTERNS, Cube, from_text, pattern_state,
						patterns_for_size, resolve_start, solved, to_text, validate_state)
from rubik.core.cube import CORNERS, EDGES
from rubik.core.patterns import load_pattern_file, save_pattern_file
from rubik.solvers import get_solver

SOLVED_TEXT = "OOOOOOOOO RRRRRRRRR WWWWWWWWW YYYYYYYYY BBBBBBBBB GGGGGGGGG"


@pytest.mark.parametrize("n", [2, 3, 4, 5])
def test_every_pattern_is_a_valid_cube(n):
	for name in patterns_for_size(n):
		validate_state(pattern_state(name, n))


def test_checkerboard_matches_the_classic_3x3_one_and_is_odd_sizes_only():
	assert np.array_equal(pattern_state("checkerboard", 3), CHECKER_BOARD)
	assert "checkerboard" in patterns_for_size(5) and "checkerboard" not in patterns_for_size(4)
	state = pattern_state("checkerboard", 5)
	assert all(state[f, r, c] == (state[f, 0, 0] if (r + c) % 2 == 0 else state[f, 0, 1])
			   for f in range(6) for r in range(5) for c in range(5))


def test_superflip_flips_every_edge_and_nothing_else():
	state, start = pattern_state("superflip", 3), solved(3)
	assert all(state[tuple(p)] == start[tuple(p)] for corner in CORNERS for p in corner)
	assert all(state[tuple(a)] == start[tuple(b)] and state[tuple(b)] == start[tuple(a)] for a, b in EDGES)


def test_six_spots_moves_only_the_centers():
	state = pattern_state("six spots", 3)
	for face in state:
		rest = set(np.delete(face.ravel(), 4))
		assert len(rest) == 1 and face[1, 1] not in rest


def test_patterns_are_read_only_and_solvable():
	state = pattern_state("cube in cube", 3)
	with pytest.raises(ValueError):
		state[0, 0, 0] = 1
	cube = Cube(state)
	cube.apply_all(get_solver().solve(state))
	assert cube.is_solved()


def test_unknown_pattern_and_wrong_size_are_errors():
	with pytest.raises(ValueError, match="unknown pattern"):
		pattern_state("nope")
	with pytest.raises(ValueError, match="doesn't exist for a 4x4"):
		pattern_state("superflip", 4)


@pytest.mark.parametrize("n", [2, 3, 4])
def test_text_round_trip(n):
	cube = Cube(size=n)
	cube.apply_all("R U' F2" if n > 2 else "R U")
	assert np.array_equal(from_text(to_text(cube.state)), cube.state)
	assert to_text(solved(3)) == SOLVED_TEXT


@pytest.mark.parametrize("text, message", [
	("OOOO RRRR", "6 faces"),
	("OOOOOOOOO RRRRRRRRR WWWWWWWWW YYYYYYYYY BBBBBBBBB GGGGGGGG", "square"),
	("OOO RRR WWW YYY BBB GGG", "square"),
	("OOOOOOOOX RRRRRRRRR WWWWWWWWW YYYYYYYYY BBBBBBBBB GGGGGGGGG", "colors are letters"),
])
def test_bad_text_is_rejected(text, message):
	with pytest.raises(ValueError, match=message):
		from_text(text)


def test_lowercase_text_is_accepted():
	assert np.array_equal(from_text(SOLVED_TEXT.lower()), solved(3))


def test_pattern_files_round_trip(tmp_path):
	path = tmp_path / "mine.json"
	state = pattern_state("six spots")
	save_pattern_file(path, "my spots", state)
	name, loaded = load_pattern_file(path)
	assert name == "my spots" and np.array_equal(loaded, state)
	assert np.array_equal(resolve_start(str(path)), state)


def test_resolve_start_accepts_names_and_text():
	assert np.array_equal(resolve_start("superflip"), pattern_state("superflip"))
	assert np.array_equal(resolve_start(SOLVED_TEXT), solved(3))


def test_every_listed_pattern_has_a_description():
	assert all(p.description for p in PATTERNS.values())
