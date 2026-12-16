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
| `Z` / `Backspace` | undo |
| `M` | scramble |
| `S` | solve (animated; 3x3 only for now) |
| `+` / `-` | faster / slower |
| `Esc` | quit |

## Solve from the command line

```bash
.venv/bin/rubik-solve "R U R' U'"
.venv/bin/rubik-solve --random 25 --seed 1 --show   # print the cube after each stage
.venv/bin/rubik-solve "Rw 2U F" --size 4            # prints the cube (no 4x4 solver yet)
```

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
  cli/          terminal printing and the rubik-solve command
tests/
```

Adding a solving method: write a class with `name`, `sizes` (the cube sizes it handles) and
`solve(start, dest) -> list[Move]` in `rubik/solvers/`, and register it in
`rubik/solvers/__init__.py`. The game and `rubik-solve` pick it up from there.

## Tests

```bash
.venv/bin/python -m pytest            # fast suite
.venv/bin/python -m pytest -m slow    # 1,000 extra random scrambles
```
