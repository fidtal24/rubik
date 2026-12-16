"""Collects the beginner solver's moves and removes simple redundancies as they arrive."""
from rubik.core.notation import COLOR_LETTERS, FACE_LETTERS, Move


class InstructionsBuffer:
	"""Takes moves named by center color ("O", "W'", ...) and keeps them named by face in the
	standard orientation ("F", "U'", ...), cancelling a move followed by its inverse and replacing
	three equal quarter turns with one turn the other way."""

	def __init__(self):
		self.instructions = []

	def append(self, instruction: str):
		to_append = True
		relative_instruction = self.make_instruction_relative(instruction)

		if len(self.instructions) > 0:
			# case where the inverse of instruction is the last instruction in instructions.
			if (self.instructions[-1][0] == relative_instruction[0]) and\
			(len(self.instructions[-1]) != len(relative_instruction)):
				self.instructions.pop(-1)
				to_append = False
			elif len(self.instructions) > 1:
				# case where the last 2 instructions are identical to the current instruction.
				if (self.instructions[-1] == relative_instruction) and (self.instructions[-2] == relative_instruction):
					self.instructions.pop(-1)
					self.instructions.pop(-1)
					# replace the three identical instructions with their inverse.
					if len(relative_instruction) == 1:
						relative_instruction += "'"
					else:
						relative_instruction = relative_instruction[0]

		if to_append:
			self.instructions.append(relative_instruction)

	@staticmethod
	def make_instruction_relative(instruction: str) -> str:
		"""Color letter to the face letter of the standard orientation: "O'" -> "F'"."""
		relative_instruction = FACE_LETTERS[COLOR_LETTERS.index(instruction[0])]

		if len(instruction) > 1:
			relative_instruction += "'"

		return relative_instruction

	def get_instruction_list(self) -> list[str]:
		return self.instructions

	def get_moves(self) -> list[Move]:
		return [Move.parse(instruction) for instruction in self.instructions]
