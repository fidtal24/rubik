"""Command line: scramble a solved cube with the given moves and print a solution.

	rubik-solve "R U R' U'"            print the solution
	rubik-solve "R U F" --show         also print the cube after each solver stage
	rubik-solve --random 25 --seed 1   random scramble
	rubik-solve "Rw 2U" --size 4       a 4x4x4 cube (printed; no solver for it yet)
	rubik-solve --start superflip      solve a named pattern, a .json pattern file, or cube text
"""
import argparse
import random
import sys

from rubik.cli.text_view import print_cube
from rubik.core import (PATTERNS, Cube, InvalidCubeError, format_moves, layer_moves, parse_moves,
						resolve_start)
from rubik.solvers import SOLVERS, UnsupportedCubeSize, get_solver


def main(argv=None) -> int:
	parser = argparse.ArgumentParser(prog="rubik-solve", description=__doc__.splitlines()[0])
	parser.add_argument("scramble", nargs="?", default="", help='moves, e.g. "R U F\'"')
	parser.add_argument("--random", type=int, metavar="N", help="use a random scramble of N moves")
	parser.add_argument("--seed", type=int, help="seed for --random")
	parser.add_argument("--size", type=int, default=3, help="cube size N (default 3)")
	parser.add_argument("--start", metavar="PATTERN|FILE|TEXT",
						help="start from a pattern (" + ", ".join(PATTERNS) + "), a .json file or cube text")
	parser.add_argument("--solver", default="beginner", choices=sorted(SOLVERS))
	parser.add_argument("--show", action="store_true", help="print the cube after each stage")
	args = parser.parse_args(argv)

	try:
		if args.size < 2:
			raise ValueError("--size must be at least 2")
		if args.random is not None:
			rng = random.Random(args.seed)
			scramble = [rng.choice(layer_moves(args.size)) for _ in range(args.random)]
		else:
			scramble = parse_moves(args.scramble)
		cube = Cube(resolve_start(args.start, args.size)) if args.start else Cube(size=args.size)
		cube.apply_all(scramble)
	except ValueError as error:
		parser.error(str(error))

	if args.start:
		print("start:", args.start)
	print("scramble:", format_moves(scramble))

	def show(stage, state):
		print(f"{stage}:")
		print_cube(state)

	solver = get_solver(args.solver, **({"observer": show} if args.show else {}))
	try:
		solution = solver.solve(cube.state)
	except UnsupportedCubeSize as error:
		print_cube(cube.state)
		print("cannot solve:", error, file=sys.stderr)
		return 1
	except InvalidCubeError as error:
		print("cannot solve:", error, file=sys.stderr)
		return 1
	print(f"solution ({len(solution)} moves):", format_moves(solution))
	return 0


if __name__ == "__main__":
	sys.exit(main())
