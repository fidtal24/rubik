"""Drawing the cube with (legacy, immediate-mode) OpenGL. No game logic here."""
from OpenGL.GL import (GL_COLOR_BUFFER_BIT, GL_DEPTH_BUFFER_BIT, GL_DEPTH_TEST, GL_LINES,
					   GL_MODELVIEW, GL_PROJECTION, GL_QUADS, glBegin, glClear, glClearColor,
					   glColor3f, glColor3fv, glEnable, glEnd, glLineWidth, glLoadIdentity,
					   glMatrixMode, glPopMatrix, glPushMatrix, glRotatef, glScalef, glTranslatef,
					   glVertex3f, glVertex3fv, glViewport)
from OpenGL.GLU import gluPerspective

from rubik.core.notation import FACE_AXES, Color, Face
from rubik.game.geometry import cubie_colors, cubie_positions, turn_degrees, turns_with
from rubik.game.state import GameState

RGB = {
	Color.ORANGE: (1, 0.5, 0),
	Color.RED: (1, 0, 0),
	Color.WHITE: (1, 1, 1),
	Color.YELLOW: (1, 1, 0),
	Color.BLUE: (0, 0, 1),
	Color.GREEN: (0, 1, 0),
	None: (0, 0, 0),  # inner, unstickered faces
}
BACKGROUND = (0.5, 0.5, 0.5, 1.0)
CUBIE_HALF_SIZE = 0.5

# the 4 corners of each face of a unit cube, in face order F, B, U, D, L, R.
FACE_QUADS = {
	Face.F: ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)),
	Face.B: ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1)),
	Face.U: ((-1, 1, -1), (1, 1, -1), (1, 1, 1), (-1, 1, 1)),
	Face.D: ((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)),
	Face.L: ((-1, -1, -1), (-1, 1, -1), (-1, 1, 1), (-1, -1, 1)),
	Face.R: ((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)),
}

VERTICES = ((1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, -1),
			(1, -1, 1), (1, 1, 1), (-1, -1, 1), (-1, 1, 1))
EDGES = ((0, 1), (0, 3), (0, 4), (2, 1), (2, 3), (2, 7),
		 (6, 3), (6, 4), (6, 7), (5, 1), (5, 4), (5, 7))


CAMERA_DISTANCE_PER_LAYER = 10 / 3


def init_gl(window_size, size: int = 3):
	width, height = window_size
	glClearColor(*BACKGROUND)
	glViewport(0, 0, width, height)
	glMatrixMode(GL_PROJECTION)
	glLoadIdentity()
	gluPerspective(45, width / height, 0.1, 200.0)
	glMatrixMode(GL_MODELVIEW)
	glLoadIdentity()

	# isometric-like view, far enough back for the whole cube
	glTranslatef(0.0, 0.0, -CAMERA_DISTANCE_PER_LAYER * size)
	glRotatef(30, 1, 0, 0)
	glRotatef(-30, 0, 1, 0)

	glEnable(GL_DEPTH_TEST)
	glLineWidth(2)


def draw_cubie(position, colors, turn=None):
	"""turn is (degrees, axis) while the cubie's layer is animating."""
	glPushMatrix()
	if turn is not None:
		glRotatef(turn[0], *turn[1])
	glTranslatef(*(c / 2 for c in position))  # doubled coordinates to cubie widths
	glScalef(CUBIE_HALF_SIZE, CUBIE_HALF_SIZE, CUBIE_HALF_SIZE)

	glBegin(GL_QUADS)
	for face in Face:
		glColor3f(*RGB[colors[face]])
		for vertex in FACE_QUADS[face]:
			glVertex3f(*vertex)
	glEnd()

	glBegin(GL_LINES)
	glColor3fv((0, 0, 0))
	for edge in EDGES:
		for vertex in edge:
			glVertex3fv(VERTICES[vertex])
	glEnd()

	glPopMatrix()


def draw(state: GameState):
	glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
	move = state.current
	turn = None
	if move is not None:
		turn = (turn_degrees(move) * state.progress, FACE_AXES[move.face])
	n = state.size
	for position in cubie_positions(n):
		moving = move is not None and turns_with(move, position, n)
		draw_cubie(position, cubie_colors(state.cube, position), turn if moving else None)
