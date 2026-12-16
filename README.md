# rubik

A Rubik's cube model, a beginner-method solver, and a 3D game (pygame + OpenGL).

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/pip install -e . --no-deps
```

## Play

```bash
.venv/bin/rubik-game          # or: .venv/bin/python -m rubik.game
```

| Key | Action |
|---|---|
| `F` `B` `U` `D` `L` `R` | turn that face clockwise |
| + `Shift` | counter-clockwise |
| + `Ctrl` | turn the whole cube that way |
| `Z` / `Backspace` | undo |
| `M` | scramble |
| `S` | solve (animated) |
| `+` / `-` | faster / slower |
| `Esc` | quit |

## Solve from the command line

```bash
.venv/bin/rubik-solve "R U R' U'"
.venv/bin/rubik-solve --random 25 --seed 1 --show   # print the cube after each stage
```

## Notation

`F` clockwise (looking at that face), `F'` counter-clockwise, `F2` half turn,
`F_` turn the whole cube the way `F` turns the front. Solvers name moves relative to the
standard orientation: orange front, white up (blue left, green right).

## Layout

```
src/rubik/
  core/         model and notation; depends on nothing else
    notation.py   Face, Color, Move (parse / format / inverse)
    cube.py       Cube: a (6, 3, 3) array of colors, moves as precomputed permutations
    patterns.py   SOLVED, CHECKER_BOARD (read-only)
    validation.py validate_state, InvalidCubeError, UnsolvableCubeError
  solvers/      solving methods; depend only on core
    base.py       the Solver interface: solve(start, dest) -> list[Move]
    beginner.py   the layer-by-layer method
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

Adding a solving method: implement `solve(start, dest=SOLVED) -> list[Move]` in
`rubik/solvers/`, and register it in `rubik/solvers/__init__.py`.

## Tests

```bash
.venv/bin/python -m pytest            # fast suite
.venv/bin/python -m pytest -m slow    # 1,000 extra random scrambles
```
