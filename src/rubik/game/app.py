"""The game window and its event loop."""
import argparse
import sys

import pygame

from rubik.core.notation import Move
from rubik.core.patterns import CHECKER_BOARD
from rubik.game import render_gl
from rubik.game.input import HELP, KeyboardInput
from rubik.game.state import GameState

WINDOW_SIZE = (800, 600)
FPS = 60
SCRAMBLE_LENGTH = 20
SPEED_STEP = 1.5


def handle_key(state: GameState, keyboard: KeyboardInput, key: int, mod: int) -> bool:
	"""Apply one key press to the game. Returns False when the game should quit."""
	action = keyboard.action(key, mod, state.size)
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
		except ValueError as error:  # invalid cube, or no solver for this size
			print("cannot solve:", error)
	elif action == "faster":
		state.change_speed(1 / SPEED_STEP)
	elif action == "slower":
		state.change_speed(SPEED_STEP)
	return True


def parse_args(argv=None):
	parser = argparse.ArgumentParser(prog="rubik-game", description="Play with a cube in 3D.")
	parser.add_argument("--size", type=int, default=3, help="cube size N, 2 or more (default 3)")
	args = parser.parse_args(argv)
	if args.size < 2:
		parser.error("--size must be at least 2")
	return args


def main(argv=None):
	args = parse_args(argv)
	pygame.init()
	pygame.display.set_mode(WINDOW_SIZE, pygame.DOUBLEBUF | pygame.OPENGL)
	pygame.display.set_caption(HELP)
	render_gl.init_gl(WINDOW_SIZE, args.size)

	state = GameState(CHECKER_BOARD if args.size == 3 else None, size=args.size)
	keyboard = KeyboardInput()
	clock = pygame.time.Clock()
	running = True
	while running:
		dt = clock.tick(FPS) / 1000.0
		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				running = False
			elif event.type == pygame.KEYDOWN:
				running = handle_key(state, keyboard, event.key, event.mod) and running

		state.update(dt)
		render_gl.draw(state)
		pygame.display.flip()

	pygame.quit()


if __name__ == "__main__":
	sys.exit(main())
