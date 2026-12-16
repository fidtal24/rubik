"""Solving methods. Each one implements rubik.solvers.base.Solver; depends only on rubik.core."""
from rubik.solvers.base import Solver, UnsupportedCubeSize
from rubik.solvers.beginner import BeginnerSolver

SOLVERS = {BeginnerSolver.name: BeginnerSolver}


def solvers_for_size(n: int) -> list:
	"""Names of the solvers that can solve an n x n x n cube."""
	return [name for name, solver in SOLVERS.items() if n in solver.sizes]


def get_solver(name: str = "beginner", **options) -> Solver:
	if name not in SOLVERS:
		raise ValueError(f"unknown solver {name!r}; available: {', '.join(SOLVERS)}")
	return SOLVERS[name](**options)


__all__ = ["Solver", "UnsupportedCubeSize", "BeginnerSolver", "SOLVERS", "get_solver", "solvers_for_size"]
