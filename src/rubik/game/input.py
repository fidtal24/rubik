"""Keyboard to game actions."""
from typing import Optional, Union

import pygame

from rubik.core.notation import Face, Move

HELP = ("F B U D L R: turn  |  Shift: counter-clockwise  |  Ctrl: whole cube  |  "
		"Z: undo  |  M: scramble  |  S: solve  |  +/-: speed  |  Esc: quit")

FACE_KEYS = {pygame.K_f: Face.F, pygame.K_b: Face.B, pygame.K_u: Face.U,
			 pygame.K_d: Face.D, pygame.K_l: Face.L, pygame.K_r: Face.R}

ACTION_KEYS = {
	pygame.K_ESCAPE: "quit",
	pygame.K_z: "undo",
	pygame.K_BACKSPACE: "undo",
	pygame.K_m: "scramble",
	pygame.K_s: "solve",
	pygame.K_PLUS: "faster",
	pygame.K_EQUALS: "faster",
	pygame.K_KP_PLUS: "faster",
	pygame.K_MINUS: "slower",
	pygame.K_KP_MINUS: "slower",
}


def action_for_key(key: int, mod: int = 0) -> Optional[Union[Move, str]]:
	"""A Move for face keys (Shift = counter-clockwise, Ctrl = whole cube), an action name for
	the other keys above, or None."""
	if key in FACE_KEYS:
		return Move(FACE_KEYS[key], 3 if mod & pygame.KMOD_SHIFT else 1, bool(mod & pygame.KMOD_CTRL))
	return ACTION_KEYS.get(key)
