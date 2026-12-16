import pytest

from rubik.cli.solve import main
from tests.conftest import is_solved, replay, SOLVED


def test_prints_a_solution_that_solves_the_scramble(capsys):
	assert main(["R U F'"]) == 0
	out = capsys.readouterr().out
	solution = out.split("moves):")[1].split()
	assert is_solved(replay(replay(SOLVED, "R U F'".split()), solution))


def test_random_scramble_is_reproducible(capsys):
	main(["--random", "20", "--seed", "4"])
	first = capsys.readouterr().out
	main(["--random", "20", "--seed", "4"])
	assert capsys.readouterr().out == first


def test_show_prints_each_stage(capsys):
	main(["R", "--show"])
	assert "final_run:" in capsys.readouterr().out


def test_bad_move_is_a_usage_error():
	with pytest.raises(SystemExit) as exit_info:
		main(["R X"])
	assert exit_info.value.code == 2
