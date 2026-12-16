"""Solving methods. Each one implements rubik.solvers.base.Solver; depends only on rubik.core."""
from rubik.solvers.base import Solver
from rubik.solvers.beginner import BeginnerSolver

SOLVERS = {BeginnerSolver.name: BeginnerSolver}


def get_solver(name: str = "beginner", **options) -> Solver:
	if name not in SOLVERS:
		raise ValueError(f"unknown solver {name!r}; available: {', '.join(SOLVERS)}")
	return SOLVERS[name](**options)


__all__ = ["Solver", "BeginnerSolver", "SOLVERS", "get_solver"]
