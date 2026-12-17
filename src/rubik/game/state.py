"""Game state: the cube, queued moves, the move being animated, and history for undo. No OpenGL."""
import random
from collections import deque
from typing import Iterable, Optional, Union

from rubik.core.cube import Cube
from rubik.core.notation import STANDARD_SCHEME, Move, MoveLike, layer_moves, parse_moves
from rubik.core.patterns import solved
from rubik.core.validation import validate_state
from rubik.solvers import Solver, get_solver

DEFAULT_SECONDS_PER_TURN = 0.3
MIN_SECONDS_PER_TURN = 0.05
MAX_SECONDS_PER_TURN = 2.0


class GameState:
	def __init__(self, start=None, solver: Solver = None, seconds_per_turn: float = DEFAULT_SECONDS_PER_TURN,
				 size: int = 3):
		self.solver = solver or get_solver()
		self.seconds_per_turn = seconds_per_turn
		self.reset(solved(size) if start is None else start)

	def reset(self, state):
		"""Start over from a new cube state (any size). Raises InvalidCubeError for impossible
		looking states; drops queued moves and history."""
		validate_state(state, "start")
		self.cube = Cube(state)
		self.queue = deque()  # (move, record in history)
		self.current: Optional[Move] = None
		self.current_is_recorded = True
		self.progress = 0.0  # 0..1 of the current move
		self.history: list[Move] = []

	@property
	def busy(self) -> bool:
		return self.current is not None or len(self.queue) > 0

	@property
	def size(self) -> int:
		return self.cube.size

	def push(self, moves: Union[str, Iterable[MoveLike]], record: bool = True):
		"""Queue moves to animate. Bad moves, or moves that don't fit this cube's size, are
		rejected before anything is queued."""
		moves = parse_moves(moves)
		for move in moves:
			move.layers(self.size)
		self.queue.extend((move, record) for move in moves)

	def update(self, dt: float):
		"""Advance the animation by dt seconds; finished moves are applied to the cube."""
		while dt > 0:
			if self.current is None:
				if not self.queue:
					return
				self.current, self.current_is_recorded = self.queue.popleft()
				self.progress = 0.0

			remaining = (1.0 - self.progress) * self.seconds_per_turn
			if dt < remaining:
				self.progress += dt / self.seconds_per_turn
				return
			dt -= remaining
			self.cube.apply(self.current)
			if self.current_is_recorded:
				self.history.append(self.current)
			self.current = None
			self.progress = 0.0

	def undo(self) -> bool:
		"""Animate the inverse of the last finished move. Only when nothing else is moving."""
		if self.busy or not self.history:
			return False
		self.push([self.history.pop().inverse()], record=False)
		return True

	def scramble(self, length: int = 20, rng: random.Random = None):
		rng = rng or random.Random()
		self.push([rng.choice(layer_moves(self.size)) for _ in range(length)])

	def solution(self) -> list[Move]:
		"""Moves that solve the cube as it is held now (after any whole-cube turns).
		Raises UnsupportedCubeSize when the solver can't solve cubes of this size."""
		standard = self.solver.solve(self.cube.state)
		# solvers name faces as in the standard orientation: rename each move to the face
		# where that center color is now.
		return [Move(self.cube.face_of(STANDARD_SCHEME[move.face]), move.turns, move.whole_cube, move.depth, move.width)
				for move in standard]

	def solve(self) -> bool:
		"""Queue the solution. Only when nothing is moving, so it starts from the current cube."""
		if self.busy:
			return False
		self.push(self.solution())
		return True

	def change_speed(self, factor: float):
		"""factor > 1 slows down, < 1 speeds up."""
		self.seconds_per_turn = min(MAX_SECONDS_PER_TURN,
									max(MIN_SECONDS_PER_TURN, self.seconds_per_turn * factor))
