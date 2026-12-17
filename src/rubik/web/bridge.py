"""The game as a JSON API for the browser (runs inside Pyodide; no pygame or OpenGL).

JavaScript keeps one WebGame, calls frame(dt) every animation frame and draws what it returns.
Every method returns a JSON string, so nothing but text crosses between Python and JavaScript.
"""
import json
from typing import Optional

from rubik.core import geometry as core_geometry
from rubik.core.notation import FACE_AXES, Face, Move
from rubik.core.patterns import PATTERNS, from_text, pattern_state, patterns_for_size, to_text
from rubik.core.validation import validate_state
from rubik.game.geometry import cubie_positions, turn_degrees, turns_with
from rubik.game.state import GameState
from rubik.solvers import solvers_for_size

MIN_SIZE, MAX_SIZE = 2, 9


def _ok(**data) -> str:
	return json.dumps({"ok": True, **data})


def _error(error) -> str:
	return json.dumps({"ok": False, "error": str(error)})


class WebGame:
	def __init__(self, size: int = 3, pattern: str = "solved"):
		self.state = GameState(pattern_state(pattern, size))
		self.pattern_name: Optional[str] = pattern
		self._move_cubies = (None, [])

	# --- what to draw ---

	def layout(self) -> str:
		"""Cubie centers (in cubie widths) and, for each of their faces F B U D L R, the index into
		frame()'s sticker list, or -1 for an inside face. Changes only with the cube size."""
		n = self.state.size
		cubies = []
		for position in cubie_positions(n):
			stickers = []
			for face in Face:
				if int(sum(p * a for p, a in zip(position, FACE_AXES[face]))) == n - 1:
					face_, row, col = core_geometry.sticker_at(n, position, FACE_AXES[face])
					stickers.append(int(face_) * n * n + row * n + col)
				else:
					stickers.append(-1)
			cubies.append({"position": [c / 2 for c in position], "stickers": stickers})
		return json.dumps({"size": n, "cubies": cubies, "faceAxes": [FACE_AXES[f] for f in Face]})

	def frame(self, dt: float) -> str:
		"""Advance the animation by dt seconds and return the stickers and the turning layer."""
		self.state.update(max(0.0, float(dt)))
		move = self.state.current
		turning = None
		if move is not None:
			if self._move_cubies[0] is not move:
				n = self.state.size
				self._move_cubies = (move, [i for i, p in enumerate(cubie_positions(n)) if turns_with(move, p, n)])
			turning = {"move": str(move), "axis": FACE_AXES[move.face], "degrees": turn_degrees(move),
					   "progress": self.state.progress, "cubies": self._move_cubies[1]}
		return json.dumps({
			"stickers": [int(v) for v in self.state.cube.state.ravel()],
			"turning": turning,
			"busy": self.state.busy,
			"queued": len(self.state.queue),
			"history": len(self.state.history),
			"solved": self.state.cube.is_solved(),
		})

	# --- actions ---

	def push(self, moves: str) -> str:
		try:
			self.state.push(moves)
		except ValueError as error:
			return _error(error)
		return _ok()

	def undo(self) -> str:
		return _ok(done=self.state.undo())

	def scramble(self, length: int = 0) -> str:
		n = self.state.size
		self.state.scramble(int(length) or max(20, 10 * n))
		return _ok()

	def solve(self) -> str:
		if self.state.busy:
			return _error("wait until the cube stops moving")
		try:
			solution = self.state.solution()
		except ValueError as error:
			return _error(error)
		self.state.push(solution)
		return _ok(moves=len(solution))

	def set_speed(self, seconds_per_turn: float) -> str:
		self.state.seconds_per_turn = 1.0
		self.state.change_speed(float(seconds_per_turn))  # clamps to the allowed range
		return _ok(seconds=self.state.seconds_per_turn)

	def set_size(self, size: int) -> str:
		size = int(size)
		if not MIN_SIZE <= size <= MAX_SIZE:
			return _error(f"size must be {MIN_SIZE} to {MAX_SIZE}")
		self.state.reset(pattern_state("solved", size))
		self.pattern_name = "solved"
		return _ok()

	def set_pattern(self, name: str) -> str:
		try:
			self.state.reset(pattern_state(name, self.state.size))
		except ValueError as error:
			return _error(error)
		self.pattern_name = name
		return _ok()

	def load_text(self, text: str) -> str:
		"""Start from a cube written in the text format (any size)."""
		try:
			state = from_text(text)
			self.state.reset(state)
		except ValueError as error:
			return _error(error)
		self.pattern_name = None
		return _ok(size=self.state.size)

	# --- information ---

	def info(self) -> str:
		n = self.state.size
		return json.dumps({
			"size": n,
			"pattern": self.pattern_name,
			"patterns": [{"name": name, "description": PATTERNS[name].description} for name in patterns_for_size(n)],
			"solvers": solvers_for_size(n),
			"text": to_text(self.state.cube.state),
			"minSize": MIN_SIZE,
			"maxSize": MAX_SIZE,
		})


def check_text(text: str) -> str:
	"""Validate a cube written in the text format without loading it (for the editor)."""
	try:
		validate_state(from_text(text))
	except ValueError as error:
		return _error(error)
	return _ok()


def parse_move(text: str) -> str:
	"""Check one move's notation; returns the normalized text."""
	try:
		return _ok(move=str(Move.parse(text)))
	except ValueError as error:
		return _error(error)
