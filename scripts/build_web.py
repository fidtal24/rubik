"""Bundle the rubik package for the browser and optionally serve the web app.

	python scripts/build_web.py           write web/rubik.zip
	python scripts/build_web.py --serve   ... and serve web/ on http://localhost:8000
	python scripts/build_web.py --serve --open   ... and open it in the browser
"""
import argparse
import functools
import http.server
import webbrowser
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "src" / "rubik"
WEB = ROOT / "web"
# the command-line tool is not needed in the browser.
LEFT_OUT = {"cli/solve.py"}


def build() -> Path:
	target = WEB / "rubik.zip"
	with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as bundle:
		for path in sorted(PACKAGE.rglob("*.py")):
			relative = path.relative_to(PACKAGE).as_posix()
			if relative not in LEFT_OUT:
				bundle.write(path, f"rubik/{relative}")
	return target


def main():
	parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
	parser.add_argument("--serve", action="store_true")
	parser.add_argument("--port", type=int, default=8000)
	parser.add_argument("--open", action="store_true", help="open the game in the default browser")
	args = parser.parse_args()
	print("wrote", build().relative_to(ROOT))
	if args.serve:
		handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(WEB))
		server = http.server.ThreadingHTTPServer(("127.0.0.1", args.port), handler)
		url = f"http://localhost:{args.port}"
		print(f"serving on {url}  (Ctrl+C to stop)")
		if args.open:
			webbrowser.open(url)
		server.serve_forever()


if __name__ == "__main__":
	main()
