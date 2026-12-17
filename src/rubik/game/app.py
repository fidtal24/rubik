"""The game window and its event loop."""
import argparse
import sys

import pygame

from rubik.core.notation import Move
from rubik.core.patterns import PATTERNS as PATTERN_NAMES, pattern_state, patterns_for_size, resolve_start
from rubik.game import render_gl
from rubik.game.input import HELP, KeyboardInput
from rubik.game.state import GameState

WINDOW_SIZE = (800, 600)
FPS = 60
SCRAMBLE_LENGTH = 20
SPEED_STEP = 1.5


def next_pattern(state: GameState) -> str:
	"""Show the next named pattern for this cube size (cycles; starts after the current one)."""
	names = patterns_for_size(state.size)
	current = getattr(state, "pattern_name", None)
	name = names[(names.index(current) + 1) % len(names)] if current in names else names[0]
	state.reset(pattern_state(name, state.size))
	state.pattern_name = name
	return name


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
	elif action == "next pattern" and not state.busy:
		print("pattern:", next_pattern(state))
	elif action == "faster":
		state.change_speed(1 / SPEED_STEP)
	elif action == "slower":
		state.change_speed(SPEED_STEP)
	return True


def parse_args(argv=None):
	parser = argparse.ArgumentParser(prog="rubik-game", description="Play with a cube in 3D.")
	parser.add_argument("--size", type=int, default=3, help="cube size N, 2 or more (default 3)")
	parser.add_argument("--start", default=None, metavar="PATTERN|FILE|TEXT",
						help="starting state: a pattern name (" + ", ".join(sorted(PATTERN_NAMES)) +
						"), a .json pattern file, or cube text (default: checkerboard, solved if none)")
	args = parser.parse_args(argv)
	if args.size < 2:
		parser.error("--size must be at least 2")
	try:
		if args.start is None:
			args.start_state = pattern_state("checkerboard" if "checkerboard" in patterns_for_size(args.size)
											 else "solved", args.size)
		else:
			args.start_state = resolve_start(args.start, args.size)
		GameState(args.start_state)  # validates it
	except ValueError as error:
		parser.error(str(error))
	return args


def main(argv=None):
	args = parse_args(argv)
	pygame.init()
	pygame.display.set_mode(WINDOW_SIZE, pygame.DOUBLEBUF | pygame.OPENGL)
	pygame.display.set_caption(HELP)
	render_gl.init_gl(WINDOW_SIZE, len(args.start_state[0]))

	state = GameState(args.start_state)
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
