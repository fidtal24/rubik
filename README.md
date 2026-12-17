# rubik

A Rubik's cube model for any size (2x2x2 and up), a beginner-method solver for 3x3x3, and a
3D game that runs in the browser.

## Setup

Python 3.14 or newer (the browser runs 3.14; development uses 3.15). With [uv](https://docs.astral.sh/uv/):

```bash
uv venv --python 3.15 .venv
uv pip install --python .venv -r requirements-dev.txt -e . --no-deps
```

or with plain `python3.15 -m venv .venv` and `.venv/bin/pip install` of the same two.

## Play

```bash
.venv/bin/python scripts/build_web.py --serve --open   # http://localhost:8000
```

The game is the Python package itself, running in the browser with
[Pyodide](https://pyodide.org) (Python 3.14) and drawn with [three.js](https://threejs.org):
rounded cubies, lighting, smooth turns. `build_web.py` bundles `src/rubik` into `web/rubik.zip`;
the page loads Python, numpy and three.js from the jsDelivr CDN, so it needs an internet
connection. Pick the size and the starting pattern in the panel, or paint your own cube; patterns
you save are kept in the browser. Drag to look around.

| Key | Action |
|---|---|
| `F` `B` `U` `D` `L` `R` | turn that face clockwise |
| + `Shift` | counter-clockwise |
| `2`…`9`, then a face key | turn only that inner layer (`2` `R` = `2R`) |
| + `Alt` | wide: the outer 2 layers (`3` `Alt`+`R` = `3Rw`) |
| `←` `→` `↑` `↓` | turn the whole cube the way the arrow points |
| `Shift` + `←` `→` | roll the cube around the front face |
| `Z` / `Backspace` | undo |
| `M` | scramble |
| `S` | solve (animated; 3x3 only for now) |
| `+` / `-` | faster / slower |

## Solve from the command line

```bash
.venv/bin/rubik-solve "R U R' U'"
.venv/bin/rubik-solve --random 25 --seed 1 --show   # print the cube after each stage
.venv/bin/rubik-solve "Rw 2U F" --size 4            # prints the cube (no 4x4 solver yet)
```

## Starting states

Named patterns: `solved`, `checkerboard` (odd sizes), `superflip`, `six spots`, `cube in cube`
(3x3). Any cube can be written as text, the 6 faces F B U D L R as color letters O R W Y B G:

```
OOOOOOOOO RRRRRRRRR WWWWWWWWW YYYYYYYYY BBBBBBBBB GGGGGGGGG
```

`rubik-solve --start superflip`, `--start my_cube.json` or `--start "<text>"`; the web page
reads and writes the same text under "Cube as text". A `.json` pattern file is
`{"name": "...", "cube": "<text>"}`.

## Notation

`F` clockwise (looking at that face), `F'` counter-clockwise, `F2` half turn,
`F_` turn the whole cube the way `F` turns the front. On bigger cubes: `2R` turns only the second
layer from the right, `Rw` the outer two layers together, `3Rw` the outer three. Solvers name
moves relative to the standard orientation: orange front, white up (blue left, green right).

A cube of size N is a `(6, N, N)` array of colors. Moves are sticker permutations generated
from the 3D geometry (`rubik/core/geometry.py`) and cached per size. Even cubes (2x2, 4x4, ...)
have no fixed centers, so orientation-based features (`center`, `face_of`, the 3x3 solver)
need an odd size.

## Layout

```
src/rubik/
  core/         model and notation; depends on nothing else
    notation.py   Face, Color, Move (parse / format / inverse)
    geometry.py   sticker positions in 3D; move permutations for any size
    cube.py       Cube: a (6, N, N) array of colors
    patterns.py   named patterns, the text format, pattern files
    validation.py validate_state, InvalidCubeError, UnsolvableCubeError
  solvers/      solving methods; depend only on core
    base.py       the Solver interface: solve(start, dest) -> list[Move], and sizes
    beginner.py   the layer-by-layer method (3x3)
    buffer.py     move simplification
  game/         game logic, no drawing
    state.py      GameState: cube, move queue, animation progress, undo
    geometry.py   cubie positions and sticker mapping
  web/          bridge.py: the game as a JSON API for the browser
  cli/          terminal printing and the rubik-solve command
tests/
web/            the browser app (index.html, main.js, style.css)
scripts/        build_web.py
```

Adding a solving method: write a class with `name`, `sizes` (the cube sizes it handles) and
`solve(start, dest) -> list[Move]` in `rubik/solvers/`, and register it in
`rubik/solvers/__init__.py`. The game and `rubik-solve` pick it up from there.

## Tests

```bash
.venv/bin/python -m pytest            # fast suite
.venv/bin/python -m pytest -m slow    # 1,000 extra random scrambles
```
