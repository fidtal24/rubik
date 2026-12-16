import random
import sys
from collections import deque

import numpy as np
import pygame
from OpenGL.GL import (GL_COLOR_BUFFER_BIT, GL_DEPTH_BUFFER_BIT, GL_DEPTH_TEST, GL_LINES,
					   GL_MODELVIEW, GL_PROJECTION, GL_QUADS, glBegin, glClear, glClearColor,
					   glColor3f, glColor3fv, glEnable, glEnd, glLineWidth, glLoadIdentity,
					   glMatrixMode, glPopMatrix, glPushMatrix, glRotatef, glScalef, glTranslatef,
					   glVertex3f, glVertex3fv, glViewport)
from OpenGL.GLU import gluPerspective

import cube_solver as solver
import patterns
import rubik

WINDOW_SIZE = (800, 600)
FPS = 60
DEFAULT_SECONDS_PER_TURN = 0.3
SCRAMBLE_LENGTH = 20

# cube geometry and appearance
# colors
ORANGE_RGB = (1, 0.5, 0)
RED_RGB = (1, 0, 0)
YELLOW_RGB = (1, 1, 0)
WHITE_RGB = (1, 1, 1)
BLUE_RGB = (0, 0, 1)
GREEN_RGB = (0, 1, 0)
BLACK_RGB = (0, 0, 0)
colors = [ORANGE_RGB, RED_RGB, WHITE_RGB, YELLOW_RGB, BLUE_RGB, GREEN_RGB, BLACK_RGB]
BLACK = 6  # index of BLACK_RGB: the inner, unstickered faces of a cubie

FACE_LETTERS = "FBUDLR"
# outward normal of each face in 3D, in face order F, B, U, D, L, R.
FACE_AXES = [(0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0), (-1, 0, 0), (1, 0, 0)]

vertices = (
	(1, -1, -1),
	(1, 1, -1),
	(-1, 1, -1),
	(-1, -1, -1),
	(1, -1, 1),
	(1, 1, 1),
	(-1, -1, 1),
	(-1, 1, 1)
)

edges = (
	(0, 1),
	(0, 3),
	(0, 4),
	(2, 1),
	(2, 3),
	(2, 7),
	(6, 3),
	(6, 4),
	(6, 7),
	(5, 1),
	(5, 4),
	(5, 7)
)

size = (0.5, 0.5, 0.5)

HELP = ("F B U D L R: turn  |  Shift: counter-clockwise  |  Ctrl: whole cube  |  "
		"M: scramble  |  S: solve  |  +/-: speed  |  Esc: quit")


def game_init():
	pygame.init()

	# Set up the display
	pygame.display.set_mode(WINDOW_SIZE, pygame.DOUBLEBUF | pygame.OPENGL)
	pygame.display.set_caption(HELP)
	glClearColor(0.5, 0.5, 0.5, 1.0)
	# Set up the 3D rendering engine (PyOpenGL)
	glViewport(0, 0, *WINDOW_SIZE)
	glMatrixMode(GL_PROJECTION)
	glLoadIdentity()
	gluPerspective(45, WINDOW_SIZE[0] / WINDOW_SIZE[1], 0.1, 50.0)
	glMatrixMode(GL_MODELVIEW)

	# isometric view
	glTranslatef(0.0, 0.0, -10)
	glRotatef(30, 1, 0, 0)
	glRotatef(-30, 0, 1, 0)

	glEnable(GL_DEPTH_TEST)
	glLineWidth(2)


def parse_move(move: str) -> tuple[int, bool, bool]:
	"""Parse "F", "F'", "F_" or "F'_" into (face, is_prime, is_whole_cube)."""
	is_whole_cube = move.endswith("_")
	base = move[:-1] if is_whole_cube else move
	if base not in rubik.VALID_MOVES:
		raise ValueError(f"invalid move {move!r}")
	return FACE_LETTERS.index(base[0]), base.endswith("'"), is_whole_cube


def turn_angle(is_prime: bool) -> int:
	"""Degrees about the face's outward normal: clockwise (seen from the face) is negative."""
	return 90 if is_prime else -90


def rotation_matrix(axis, degrees: float) -> np.ndarray:
	"""Right-handed rotation about a unit axis (Rodrigues' formula)."""
	x, y, z = axis
	theta = np.radians(degrees)
	c, s = np.cos(theta), np.sin(theta)
	k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
	u = np.array([[x], [y], [z]])
	return c * np.eye(3) + (1 - c) * (u @ u.T) + s * k


class Rubik3D:
	"""The cube model plus the 27 cubies that draw it."""

	def __init__(self, start=patterns.DEFAULT):
		self.rubik = rubik.Rubik(start)
		# order: z = -1 sheet, then z = 0, then z = 1; inside each sheet y from -1 to 1, then x.
		self.cubes = [Cube([x, y, z], size) for z in (-1, 0, 1) for y in (-1, 0, 1) for x in (-1, 0, 1)]
		self.update_colors()

	def get_val(self, face, row, col):
		return self.rubik.get_val(face, row, col)

	def update_colors(self):
		f, b, u, d, l, r = rubik.F, rubik.B, rubik.U, rubik.D, rubik.L, rubik.R
		v = self.get_val
		k = BLACK
		# back sheet (z = -1)
		self.cubes[0].colors = [k, v(b, 2, 2), k, v(d, 2, 0), v(l, 2, 0), k]
		self.cubes[1].colors = [k, v(b, 2, 1), k, v(d, 2, 1), k, k]
		self.cubes[2].colors = [k, v(b, 2, 0), k, v(d, 2, 2), k, v(r, 2, 2)]
		self.cubes[3].colors = [k, v(b, 1, 2), k, k, v(l, 1, 0), k]
		self.cubes[4].colors = [k, v(b, 1, 1), k, k, k, k]
		self.cubes[5].colors = [k, v(b, 1, 0), k, k, k, v(r, 1, 2)]
		self.cubes[6].colors = [k, v(b, 0, 2), v(u, 0, 0), k, v(l, 0, 0), k]
		self.cubes[7].colors = [k, v(b, 0, 1), v(u, 0, 1), k, k, k]
		self.cubes[8].colors = [k, v(b, 0, 0), v(u, 0, 2), k, k, v(r, 0, 2)]
		# middle sheet (z = 0)
		self.cubes[9].colors = [k, k, k, v(d, 1, 0), v(l, 2, 1), k]
		self.cubes[10].colors = [k, k, k, v(d, 1, 1), k, k]
		self.cubes[11].colors = [k, k, k, v(d, 1, 2), k, v(r, 2, 1)]
		self.cubes[12].colors = [k, k, k, k, v(l, 1, 1), k]
		self.cubes[13].colors = [k, k, k, k, k, k]
		self.cubes[14].colors = [k, k, k, k, k, v(r, 1, 1)]
		self.cubes[15].colors = [k, k, v(u, 1, 0), k, v(l, 0, 1), k]
		self.cubes[16].colors = [k, k, v(u, 1, 1), k, k, k]
		self.cubes[17].colors = [k, k, v(u, 1, 2), k, k, v(r, 0, 1)]
		# front sheet (z = 1)
		self.cubes[18].colors = [v(f, 2, 0), k, k, v(d, 0, 0), v(l, 2, 2), k]
		self.cubes[19].colors = [v(f, 2, 1), k, k, v(d, 0, 1), k, k]
		self.cubes[20].colors = [v(f, 2, 2), k, k, v(d, 0, 2), k, v(r, 2, 0)]
		self.cubes[21].colors = [v(f, 1, 0), k, k, k, v(l, 1, 2), k]
		self.cubes[22].colors = [v(f, 1, 1), k, k, k, k, k]
		self.cubes[23].colors = [v(f, 1, 2), k, k, k, k, v(r, 1, 0)]
		self.cubes[24].colors = [v(f, 0, 0), k, v(u, 2, 0), k, v(l, 0, 2), k]
		self.cubes[25].colors = [v(f, 0, 1), k, v(u, 2, 1), k, k, k]
		self.cubes[26].colors = [v(f, 0, 2), k, v(u, 2, 2), k, k, v(r, 0, 0)]

	def cubes_in_move(self, face: int, is_whole_cube: bool) -> list:
		"""The cubies that turn with this move."""
		if is_whole_cube:
			return list(self.cubes)
		axis = FACE_AXES[face]
		return [cube for cube in self.cubes if np.dot(cube.position, axis) == 1]

	def apply_move(self, move: str):
		"""Apply a move to the model and recolor the cubies."""
		face, is_prime, is_whole_cube = parse_move(move)
		if is_whole_cube:
			# the face that ends up in front (and on the right) is the one the turn brings there.
			back_rotation = rotation_matrix(FACE_AXES[face], -turn_angle(is_prime))

			def center_brought_to(direction):
				source = tuple(int(round(c)) for c in back_rotation @ np.array(direction))
				return self.get_val(FACE_AXES.index(source), rubik.MIDDLE, rubik.MIDDLE)

			front_color = center_brought_to(FACE_AXES[rubik.F])
			right_color = center_brought_to(FACE_AXES[rubik.R])
			self.rubik.bring_face_to_front(front_color, right_color, rubik.R)
		else:
			self.rubik.rot(move.rstrip("_"))
		self.update_colors()

	def get_instructions_to_solve(self, dest=patterns.DEFAULT) -> list[str]:
		"""Moves that solve the cube as it is currently turned in the view."""
		standard_solution = solver.Solver(self.rubik.cube, dest).solve()
		# the solver names faces as in the standard orientation (orange front, white up):
		# rename each move to the face where that center color is now.
		centers = list(self.rubik.cube[:, rubik.MIDDLE, rubik.MIDDLE])
		renamed = []
		for move in standard_solution:
			color = solver.STANDARD_CENTERS[FACE_LETTERS.index(move[0])]
			renamed.append(FACE_LETTERS[centers.index(color)] + move[1:])
		return renamed


class Cube:
	"""One of the 27 small cubes (cubies)."""

	def __init__(self, position, size):
		self.position = tuple(position)
		self.size = size
		self.colors = [BLACK] * 6

	def render(self, turn=None):
		"""Draw the cubie. turn is (degrees, axis) while its sheet is animating."""
		glPushMatrix()
		if turn is not None:
			glRotatef(turn[0], *turn[1])
		glTranslatef(*self.position)
		glScalef(*self.size)

		# Draw the cube with different colors for each face
		glBegin(GL_QUADS)
		# Front face
		glColor3f(*colors[self.colors[rubik.F]])
		glVertex3f(-1, -1, 1)
		glVertex3f(1, -1, 1)
		glVertex3f(1, 1, 1)
		glVertex3f(-1, 1, 1)

		# Back face
		glColor3f(*colors[self.colors[rubik.B]])
		glVertex3f(-1, -1, -1)
		glVertex3f(1, -1, -1)
		glVertex3f(1, 1, -1)
		glVertex3f(-1, 1, -1)

		# Up face
		glColor3f(*colors[self.colors[rubik.U]])
		glVertex3f(-1, 1, -1)
		glVertex3f(1, 1, -1)
		glVertex3f(1, 1, 1)
		glVertex3f(-1, 1, 1)

		# Down face
		glColor3f(*colors[self.colors[rubik.D]])
		glVertex3f(-1, -1, -1)
		glVertex3f(1, -1, -1)
		glVertex3f(1, -1, 1)
		glVertex3f(-1, -1, 1)

		# Left face
		glColor3f(*colors[self.colors[rubik.L]])
		glVertex3f(-1, -1, -1)
		glVertex3f(-1, 1, -1)
		glVertex3f(-1, 1, 1)
		glVertex3f(-1, -1, 1)

		# Right face
		glColor3f(*colors[self.colors[rubik.R]])
		glVertex3f(1, -1, -1)
		glVertex3f(1, 1, -1)
		glVertex3f(1, 1, 1)
		glVertex3f(1, -1, 1)

		glEnd()

		glBegin(GL_LINES)
		glColor3fv((0, 0, 0))
		for edge in edges:
			for vertex in edge:
				glVertex3fv(vertices[vertex])
		glEnd()

		glPopMatrix()


class MoveAnimator:
	"""Plays queued moves one at a time, a little each frame, based on elapsed time."""

	def __init__(self, cube3d: Rubik3D, seconds_per_turn: float = DEFAULT_SECONDS_PER_TURN):
		self.cube3d = cube3d
		self.seconds_per_turn = seconds_per_turn
		self.queue = deque()
		self.current = None  # (move, face, is_prime, is_whole_cube)
		self.progress = 0.0  # 0..1 of the current move

	@property
	def busy(self) -> bool:
		return self.current is not None or len(self.queue) > 0

	def push(self, moves: list[str]):
		for move in moves:
			parse_move(move)  # reject bad moves now, not mid-animation
		self.queue.extend(moves)

	def update(self, dt: float):
		"""Advance the animation by dt seconds; finished moves are applied to the model."""
		while dt > 0:
			if self.current is None:
				if not self.queue:
					return
				move = self.queue.popleft()
				self.current = (move, *parse_move(move))
				self.progress = 0.0

			remaining = (1.0 - self.progress) * self.seconds_per_turn
			if dt < remaining:
				self.progress += dt / self.seconds_per_turn
				return
			dt -= remaining
			self.cube3d.apply_move(self.current[0])
			self.current = None
			self.progress = 0.0

	def current_turn(self):
		"""(degrees, axis, moving cubies) for the move being animated, or None."""
		if self.current is None:
			return None
		_, face, is_prime, is_whole_cube = self.current
		degrees = turn_angle(is_prime) * self.progress
		return degrees, FACE_AXES[face], self.cube3d.cubes_in_move(face, is_whole_cube)


def render(cube3d: Rubik3D, animator: MoveAnimator):
	glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
	current = animator.current_turn()
	moving = set(map(id, current[2])) if current else set()
	for cube in cube3d.cubes:
		cube.render((current[0], current[1]) if id(cube) in moving else None)


def move_for_key(event) -> str:
	"""The move for a key press, or None. Shift = counter-clockwise, Ctrl = whole cube."""
	letter = pygame.key.name(event.key).upper()
	if letter not in FACE_LETTERS or len(letter) != 1:
		return None
	move = letter
	if event.mod & pygame.KMOD_SHIFT:
		move += "'"
	if event.mod & pygame.KMOD_CTRL:
		move += "_"
	return move


def main():
	game_init()
	cube3d = Rubik3D(patterns.CHECKER_BOARD)
	animator = MoveAnimator(cube3d)
	clock = pygame.time.Clock()

	while True:
		dt = clock.tick(FPS) / 1000.0

		for event in pygame.event.get():
			if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
				pygame.quit()
				sys.exit()
			if event.type != pygame.KEYDOWN:
				continue

			move = move_for_key(event)
			if move is not None:
				animator.push([move])
			elif event.key == pygame.K_m:
				animator.push([random.choice(rubik.VALID_MOVES) for _ in range(SCRAMBLE_LENGTH)])
			elif event.key == pygame.K_s and not animator.busy:
				try:
					animator.push(cube3d.get_instructions_to_solve())
				except solver.InvalidCubeError as error:
					print("cannot solve:", error)
			elif event.key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
				animator.seconds_per_turn = max(0.05, animator.seconds_per_turn / 1.5)
			elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
				animator.seconds_per_turn = min(2.0, animator.seconds_per_turn * 1.5)

		animator.update(dt)
		render(cube3d, animator)
		pygame.display.flip()


if __name__ == "__main__":
	main()
