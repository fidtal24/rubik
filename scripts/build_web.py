"""Bundle the rubik package for the browser and optionally serve the web app.

	python scripts/build_web.py           write web/rubik.zip
	python scripts/build_web.py --serve   ... and serve web/ on http://localhost:8000
"""
import argparse
import functools
import http.server
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "src" / "rubik"
WEB = ROOT / "web"
# desktop-only modules (pygame / OpenGL) are left out of the browser bundle.
DESKTOP_ONLY = {"game/app.py", "game/input.py", "game/render_gl.py", "game/__main__.py", "cli/solve.py"}


def build() -> Path:
	target = WEB / "rubik.zip"
	with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as bundle:
		for path in sorted(PACKAGE.rglob("*.py")):
			relative = path.relative_to(PACKAGE).as_posix()
			if relative not in DESKTOP_ONLY:
				bundle.write(path, f"rubik/{relative}")
	return target


def main():
	parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
	parser.add_argument("--serve", action="store_true")
	parser.add_argument("--port", type=int, default=8000)
	args = parser.parse_args()
	print("wrote", build().relative_to(ROOT))
	if args.serve:
		handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(WEB))
		print(f"serving on http://localhost:{args.port}  (Ctrl+C to stop)")
		http.server.ThreadingHTTPServer(("127.0.0.1", args.port), handler).serve_forever()


if __name__ == "__main__":
	main()
