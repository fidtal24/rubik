"""Printing a cube state of any size in the terminal with ANSI colors, as an unfolded net:

	   U
	L  F  R  B
	   D
"""
from rubik.core.notation import Color, Face

_ANSI = {
	Color.ORANGE: "\033[1;35;48;5;208m",
	Color.RED: "\033[1;30;41m",
	Color.WHITE: "\033[1;30;47m",
	Color.YELLOW: "\033[1;30;43m",
	Color.BLUE: "\033[1;30;44m",
	Color.GREEN: "\033[1;30;42m",
}
_RESET = "\033[0m"


def color(tile_val: int) -> str:
	return _ANSI[Color(int(tile_val))] + " " + _RESET


def _row(state, face: Face, row: int) -> str:
	return "".join(color(v) for v in state[face, row])


def cube_lines(state) -> list:
	n = state.shape[1]
	pad = " " * (n + 1)
	lines = [pad + "|" + _row(state, Face.U, r) + "|" for r in range(n)]
	lines.append("")
	lines += ["|" + "|".join(_row(state, f, r) for f in (Face.L, Face.F, Face.R, Face.B)) + "|" for r in range(n)]
	lines.append("")
	lines += [pad + "|" + _row(state, Face.D, r) + "|" for r in range(n)]
	return lines


def print_cube(state):
	print("\n".join(cube_lines(state)) + "\n")
