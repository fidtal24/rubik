"""Keyboard to game actions."""
from typing import Optional, Union

import pygame

from rubik.core.notation import Face, Move

HELP = ("F B U D L R: turn  |  Shift: counter-clockwise  |  1-9 first: inner layer  |  Alt: wide  |  "
		"Arrows: turn the cube  |  Z: undo  |  M: scramble  |  S: solve  |  P: next pattern  |  +/-: speed  |  Esc: quit")

FACE_KEYS = {pygame.K_f: Face.F, pygame.K_b: Face.B, pygame.K_u: Face.U,
			 pygame.K_d: Face.D, pygame.K_l: Face.L, pygame.K_r: Face.R}
LAYER_KEYS = {getattr(pygame, f"K_{i}"): i for i in range(1, 10)}

# arrows turn the whole cube the way the arrow points (the front face moves that way);
# Shift + left / right rolls it around the front face instead.
ARROW_MOVES = {
	pygame.K_LEFT: Move(Face.U, 1, whole_cube=True),
	pygame.K_RIGHT: Move(Face.U, 3, whole_cube=True),
	pygame.K_UP: Move(Face.R, 1, whole_cube=True),
	pygame.K_DOWN: Move(Face.R, 3, whole_cube=True),
}
ROLL_MOVES = {
	pygame.K_LEFT: Move(Face.F, 3, whole_cube=True),
	pygame.K_RIGHT: Move(Face.F, 1, whole_cube=True),
}

ACTION_KEYS = {
	pygame.K_ESCAPE: "quit",
	pygame.K_z: "undo",
	pygame.K_BACKSPACE: "undo",
	pygame.K_m: "scramble",
	pygame.K_s: "solve",
	pygame.K_p: "next pattern",
	pygame.K_PLUS: "faster",
	pygame.K_EQUALS: "faster",
	pygame.K_KP_PLUS: "faster",
	pygame.K_MINUS: "slower",
	pygame.K_KP_MINUS: "slower",
}


class KeyboardInput:
	"""Turns key presses into moves and actions. A number key before a face key picks the layer:
	"2" then "R" is 2R (the second layer); with Alt held, "3" then "R" is 3Rw (the outer 3)."""

	def __init__(self):
		self.pending_layer: Optional[int] = None

	def action(self, key: int, mod: int = 0, size: int = 3) -> Optional[Union[Move, str]]:
		"""A Move, an action name from ACTION_KEYS, or None (ignored, or waiting for a face key)."""
		if key in LAYER_KEYS:
			self.pending_layer = LAYER_KEYS[key]
			return None
		layer, self.pending_layer = self.pending_layer, None
		if key in ARROW_MOVES:
			if mod & pygame.KMOD_SHIFT and key in ROLL_MOVES:
				return ROLL_MOVES[key]
			return ARROW_MOVES[key]
		if key not in FACE_KEYS:
			return ACTION_KEYS.get(key)

		turns = 3 if mod & pygame.KMOD_SHIFT else 1
		if mod & pygame.KMOD_CTRL:
			return Move(FACE_KEYS[key], turns, whole_cube=True)
		if mod & pygame.KMOD_ALT:
			move = Move(FACE_KEYS[key], turns, width=layer or 2)
		else:
			move = Move(FACE_KEYS[key], turns, depth=(layer or 1) - 1)
		try:
			move.layers(size)
		except ValueError:
			return None  # that layer doesn't exist on this cube
		return move
