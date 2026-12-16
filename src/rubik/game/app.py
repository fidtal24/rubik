"""The game window and its event loop."""
import sys

import pygame

from rubik.core.notation import Move
from rubik.core.patterns import CHECKER_BOARD
from rubik.core.validation import InvalidCubeError
from rubik.game import render_gl
from rubik.game.input import HELP, action_for_key
from rubik.game.state import GameState

WINDOW_SIZE = (800, 600)
FPS = 60
SCRAMBLE_LENGTH = 20
SPEED_STEP = 1.5


def handle_key(state: GameState, key: int, mod: int) -> bool:
	"""Apply one key press to the game. Returns False when the game should quit."""
	action = action_for_key(key, mod)
	if isinstance(action, Move):
		state.push([action])
	elif action == "quit":
		return False
	elif action == "undo":
		state.undo()
	elif action == "scramble":
		state.scramble(SCRAMBLE_LENGTH)
	elif action == "solve":
		try:
			state.solve()
		except InvalidCubeError as error:
			print("cannot solve:", error)
	elif action == "faster":
		state.change_speed(1 / SPEED_STEP)
	elif action == "slower":
		state.change_speed(SPEED_STEP)
	return True


def main(start=CHECKER_BOARD):
	pygame.init()
	pygame.display.set_mode(WINDOW_SIZE, pygame.DOUBLEBUF | pygame.OPENGL)
	pygame.display.set_caption(HELP)
	render_gl.init_gl(WINDOW_SIZE)

	state = GameState(start)
	clock = pygame.time.Clock()
	running = True
	while running:
		dt = clock.tick(FPS) / 1000.0
		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				running = False
			elif event.type == pygame.KEYDOWN:
				running = handle_key(state, event.key, event.mod) and running

		state.update(dt)
		render_gl.draw(state)
		pygame.display.flip()

	pygame.quit()


if __name__ == "__main__":
	sys.exit(main())
