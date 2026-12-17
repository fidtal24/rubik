# rubik

A Rubik's cube model for any size (2x2x2 and up), a beginner-method solver for 3x3x3, and a
3D game (pygame + OpenGL).

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/pip install -e . --no-deps
```

## Play

```bash
.venv/bin/rubik-game          # or: .venv/bin/python -m rubik.game
.venv/bin/rubik-game --size 5 # any size from 2
```

| Key | Action |
|---|---|
| `F` `B` `U` `D` `L` `R` | turn that face clockwise |
| + `Shift` | counter-clockwise |
| `2`…`9`, then a face key | turn only that inner layer (`2` `R` = `2R`) |
| + `Alt` | wide: the outer 2 layers (`3` `Alt`+`R` = `3Rw`) |
| + `Ctrl` | turn the whole cube that way |
| `←` `→` `↑` `↓` | turn the whole cube the way the arrow points |
| `Shift` + `←` `→` | roll the cube around the front face |
| `Z` / `Backspace` | undo |
| `M` | scramble |
| `S` | solve (animated; 3x3 only for now) |
| `P` | next pattern |
| `+` / `-` | faster / slower |
| `Esc` | quit |

## Play in the browser

The web version runs the same Python package in the browser (with [Pyodide](https://pyodide.org))
and draws it with [three.js](https://threejs.org): rounded cubies, lighting, smooth turns. It
also has a pattern picker and a sticker editor for making your own starting cube.

```bash
.venv/bin/python scripts/build_web.py --serve   # then open http://localhost:8000
```

`build_web.py` bundles `src/rubik` (without the pygame parts) into `web/rubik.zip`; the page
loads Python and numpy from the jsDelivr CDN on first visit. Drag to look around; the keys are
the same as in the desktop game (whole-cube turns are on the arrow keys only, since the browser
keeps Ctrl shortcuts for itself). Patterns you save in the editor are kept in the browser.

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

`rubik-game --start superflip`, `--start my_cube.json` or `--start "<text>"` (also for
`rubik-solve`). A `.json` pattern file is `{"name": "...", "cube": "<text>"}`.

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
    patterns.py   SOLVED, CHECKER_BOARD (read-only)
    validation.py validate_state, InvalidCubeError, UnsolvableCubeError
  solvers/      solving methods; depend only on core
    base.py       the Solver interface: solve(start, dest) -> list[Move], and sizes
    beginner.py   the layer-by-layer method (3x3)
    buffer.py     move simplification
  game/         the 3D game
    state.py      GameState: cube, move queue, animation progress, undo (no OpenGL)
    geometry.py   cubie positions and sticker mapping (no OpenGL)
    input.py      keys to actions
    render_gl.py  drawing
    app.py        window and event loop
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
