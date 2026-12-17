import json

import numpy as np

from rubik.core import Cube, pattern_state, solved, to_text
from rubik.web.bridge import WebGame, check_text, parse_move


def call(result: str) -> dict:
	return json.loads(result)


def test_layout_lists_every_sticker_once_per_size():
	for n in (2, 3, 4):
		layout = call(WebGame(n).layout())
		indices = [i for c in layout["cubies"] for i in c["stickers"] if i >= 0]
		assert sorted(indices) == list(range(6 * n * n))
		assert layout["size"] == n


def test_layout_matches_the_model_stickers():
	game = WebGame(3, "superflip")
	layout, frame = call(game.layout()), call(game.frame(0))
	state = np.array(game.state.cube.state).ravel()
	for cubie in layout["cubies"]:
		for index in cubie["stickers"]:
			if index >= 0:
				assert frame["stickers"][index] == state[index]


def test_moves_animate_then_apply():
	game = WebGame(3)
	assert call(game.push("R U"))["ok"]
	frame = call(game.frame(0.1))
	assert frame["turning"]["move"] == "R" and len(frame["turning"]["cubies"]) == 9
	assert frame["solved"] and frame["busy"]
	frame = call(game.frame(10))
	assert not frame["busy"] and frame["turning"] is None and frame["history"] == 2
	expected = Cube()
	expected.apply_all("R U")
	assert frame["stickers"] == [int(v) for v in expected.state.ravel()]


def test_bad_moves_report_an_error():
	result = call(WebGame(3).push("R Q"))
	assert not result["ok"] and "invalid move" in result["error"]
	assert not call(WebGame(3).push("4R"))["ok"]


def test_scramble_solve_and_undo():
	game = WebGame(3)
	game.scramble(15)
	game.frame(100)
	result = call(game.solve())
	assert result["ok"] and result["moves"] > 0
	assert call(game.frame(1000))["solved"]
	assert call(game.undo())["done"]


def test_solve_on_a_size_without_a_solver_explains():
	game = WebGame(4)
	game.push("Rw")
	game.frame(10)
	result = call(game.solve())
	assert not result["ok"] and "3x3" in result["error"]
	assert call(game.info())["solvers"] == []


def test_size_and_patterns():
	game = WebGame(3)
	assert call(game.set_size(5))["ok"]
	info = call(game.info())
	assert info["size"] == 5 and "checkerboard" in [p["name"] for p in info["patterns"]]
	assert call(game.set_pattern("checkerboard"))["ok"]
	assert call(game.info())["text"] == to_text(pattern_state("checkerboard", 5))
	assert not call(game.set_pattern("superflip"))["ok"]
	assert not call(game.set_size(1))["ok"]


def test_loading_text_and_checking_it():
	game = WebGame(3)
	text = to_text(pattern_state("six spots"))
	assert call(check_text(text))["ok"]
	assert call(game.load_text(text))["ok"] and call(game.info())["pattern"] is None
	mirrored = to_text(solved(3)).split()
	mirrored[4], mirrored[5] = mirrored[5], mirrored[4]
	result = call(check_text(" ".join(mirrored)))
	assert not result["ok"] and "mirror" in result["error"]
	assert not call(game.load_text("nonsense"))["ok"]


def test_speed_is_clamped():
	game = WebGame(3)
	assert call(game.set_speed(0.001))["seconds"] == 0.05
	assert call(game.set_speed(0.4))["seconds"] == 0.4


def test_parse_move():
	assert call(parse_move("2Rw"))["move"] == "Rw"
	assert not call(parse_move("Q"))["ok"]


def test_bridge_runs_without_pygame_or_opengl(tmp_path):
	"""The browser has no pygame: the bundle must import and play with both blocked."""
	import subprocess
	import sys
	from pathlib import Path

	root = Path(__file__).resolve().parent.parent
	subprocess.run([sys.executable, str(root / "scripts" / "build_web.py")], check=True, capture_output=True)
	script = (
		"import sys, zipfile\n"
		"sys.modules['pygame'] = None\n"
		"sys.modules['OpenGL'] = None\n"
		f"zipfile.ZipFile({str(root / 'web' / 'rubik.zip')!r}).extractall({str(tmp_path)!r})\n"
		f"sys.path.insert(0, {str(tmp_path)!r})\n"
		"from rubik.web.bridge import WebGame\n"
		"game = WebGame(3, 'checkerboard')\n"
		"game.scramble(5); game.frame(100); game.solve(); game.frame(1000)\n"
		"import json; assert json.loads(game.frame(0))['solved']\n"
	)
	subprocess.run([sys.executable, "-I", "-c", script], check=True)
