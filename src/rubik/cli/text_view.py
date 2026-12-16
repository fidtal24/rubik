"""Printing a cube state in the terminal with ANSI colors."""
from rubik.core.cube import FIRST, LAST, MIDDLE
from rubik.core.notation import Face

F, B, U, D, L, R = Face

# color functions:
def red(text):
	return "\033[1;30;41m" + text + "\033[0m"

def orange(text):
	return "\033[1;35;48;5;208m" + text + "\033[0m"

def white(text):
	return "\033[1;30;47m" + text + "\033[0m"

def yellow(text):
	return "\033[1;30;43m" + text + "\033[0m"

def blue(text):
	return "\033[1;30;44m" + text + "\033[0m"

def green(text):
	return "\033[1;30;42m" + text + "\033[0m"


colors = [orange, red, white, yellow, blue, green]
def color(tile_val: int):
	return colors[tile_val](" ")


def print_cube_isometric(state):
	print("		  ____")
	print("		 |" + color(state[B, FIRST, LAST]) + color(state[B, FIRST, MIDDLE]) + color(state[B, FIRST, FIRST]) +"|")
	print("		 |" + color(state[B, MIDDLE, LAST]) + color(state[B, MIDDLE, MIDDLE]) + color(state[B, MIDDLE, FIRST]) +"|")
	print("		 |" + color(state[B, LAST, LAST]) + color(state[B, LAST, MIDDLE]) + color(state[B, LAST, FIRST]) +"|")
	print("   ____   ____")
	print("  /" + color(state[L, FIRST, LAST]) + color(state[L, FIRST, MIDDLE]) + color(state[L, FIRST, FIRST]) +"/  /" + color(state[U, FIRST, FIRST]) + color(state[U, FIRST, MIDDLE]) + color(state[U, FIRST, LAST]) +"/" + color(state[R, FIRST, LAST]) + "|")
	print(" /" + color(state[L, MIDDLE, LAST]) + color(state[L, MIDDLE, MIDDLE]) + color(state[L, MIDDLE, FIRST]) +"/  /" + color(state[U, MIDDLE, FIRST]) + color(state[U, MIDDLE, MIDDLE]) + color(state[U, MIDDLE, LAST]) +"/" + color(state[R, FIRST, MIDDLE]) + color(state[R, MIDDLE, LAST]) + "|")
	print("/" + color(state[L, LAST, LAST]) + color(state[L, LAST, MIDDLE]) + color(state[L, LAST, FIRST]) +"/  /" + color(state[U, LAST, FIRST]) + color(state[U, LAST, MIDDLE]) + color(state[U, LAST, LAST]) +"/" + color(state[R, FIRST, FIRST]) + color(state[R, MIDDLE, MIDDLE]) + color(state[R, LAST, LAST]) + "|")
	print("	   |" + color(state[F, FIRST, FIRST]) + color(state[F, FIRST, MIDDLE]) + color(state[F, FIRST, LAST]) +"|" + color(state[R, MIDDLE, FIRST]) + color(state[R, LAST, MIDDLE]) + "/")
	print("	   |" + color(state[F, MIDDLE, FIRST]) + color(state[F, MIDDLE, MIDDLE]) + color(state[F, MIDDLE, LAST]) +"|" + color(state[R, LAST, FIRST]) + "/")
	print("	   |" + color(state[F, LAST, FIRST]) + color(state[F, LAST, MIDDLE]) + color(state[F, LAST, LAST]) +"|/")
	print("		  ____")
	print("		 /" + color(state[D, LAST, FIRST]) + color(state[D, LAST, MIDDLE]) + color(state[D, LAST, LAST]) + "/")
	print("		/" + color(state[D, MIDDLE, FIRST]) + color(state[D, MIDDLE, MIDDLE]) + color(state[D, MIDDLE, LAST]) + "/")
	print("	   /" + color(state[D, FIRST, FIRST]) + color(state[D, FIRST, MIDDLE]) + color(state[D, FIRST, LAST]) + "/")

def print_cube(state):
	print("	|" + color(state[U, FIRST, FIRST])  + color(state[U, FIRST, MIDDLE])  + color(state[U, FIRST, LAST])  +"|")
	print("	|" + color(state[U, MIDDLE, FIRST]) + color(state[U, MIDDLE, MIDDLE]) + color(state[U, MIDDLE, LAST]) +"|")
	print("	|" + color(state[U, LAST, FIRST])   + color(state[U, LAST, MIDDLE])   + color(state[U, LAST, LAST])   +"|")
	print()
	print("|" + color(state[L, FIRST, FIRST])  + color(state[L, FIRST, MIDDLE])  + color(state[L, FIRST, LAST])  +"|" + color(state[F, FIRST, FIRST])  + color(state[F, FIRST, MIDDLE])  + color(state[F, FIRST, LAST])  + "|" + color(state[R, FIRST, FIRST])  + color(state[R, FIRST, MIDDLE])  + color(state[R, FIRST, LAST])  + "|" + color(state[B, FIRST, FIRST])  + color(state[B, FIRST, MIDDLE])  + color(state[B, FIRST, LAST])  + "|")
	print("|" + color(state[L, MIDDLE, FIRST]) + color(state[L, MIDDLE, MIDDLE]) + color(state[L, MIDDLE, LAST]) +"|" + color(state[F, MIDDLE, FIRST]) + color(state[F, MIDDLE, MIDDLE]) + color(state[F, MIDDLE, LAST]) + "|" + color(state[R, MIDDLE, FIRST]) + color(state[R, MIDDLE, MIDDLE]) + color(state[R, MIDDLE, LAST]) + "|" + color(state[B, MIDDLE, FIRST]) + color(state[B, MIDDLE, MIDDLE]) + color(state[B, MIDDLE, LAST]) + "|")
	print("|" + color(state[L, LAST, FIRST])   + color(state[L, LAST, MIDDLE])   + color(state[L, LAST, LAST])   +"|" + color(state[F, LAST, FIRST])   + color(state[F, LAST, MIDDLE])   + color(state[F, LAST, LAST])   + "|" + color(state[R, LAST, FIRST])   + color(state[R, LAST, MIDDLE])   + color(state[R, LAST, LAST])   + "|" + color(state[B, LAST, FIRST])   + color(state[B, LAST, MIDDLE])   + color(state[B, LAST, LAST])   + "|")
	print()
	print("	|" + color(state[D, FIRST, FIRST])  + color(state[D, FIRST, MIDDLE])  + color(state[D, FIRST, LAST])  +"|")
	print("	|" + color(state[D, MIDDLE, FIRST]) + color(state[D, MIDDLE, MIDDLE]) + color(state[D, MIDDLE, LAST]) +"|")
	print("	|" + color(state[D, LAST, FIRST])   + color(state[D, LAST, MIDDLE])   + color(state[D, LAST, LAST])   +"|")
	print("\n")
