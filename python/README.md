# SimpleGames 🎮

Browse 25 games and simulations, watch solvers compete and replay seeded rounds.
See the [game catalog](CATALOG.md) for screenshots, controls and individual launch commands.

```bash
cd python
uv sync --locked
make hub
```

![SimpleGames desktop library](catalog/library.png)

## Desktop library

Use `make hub` or `uv run python -m hub`. In an activated pip virtual environment,
use `python -m hub`. Press 1 for Library, 2 for Solver lab or 3 for Replays.

Select a category, scroll through pages, or use the arrow keys. Enter launches the
selected game. Close the game window to return. A coral dot marks entries with
seeded replay. Click the seed to replace it or choose Roll for a random seed.
Chess Replay opens the sample PGN. Use `make chess PGN="path/to/game.pgn"`
to load a different game.

## Solver comparisons

The solver lab runs five Minesweeper strategies on the same expert boards.
Set the first seed and board count, then choose **Run comparison**. Each column
uses the same seed and center opening across all strategies, including Random.
Select a green win or coral loss to inspect the round. The table ranks strategies
by wins, then by mean safe cells opened.

![Minesweeper solver comparison](catalog/solver-lab.png)

```bash
make benchmark
make benchmark ARGS="--seed 42 --rounds 100 --output results.json"
uv run python -m hub.benchmark --solvers basic_solver csp_solver --rounds 10
```

The JSON report includes the summary and individual runs. Use a new filename
for each export. A move counts one reveal or flag action. Flood fill counts as
one reveal. Timing includes engine setup and play, excludes rendering, and
varies with hardware and load.

## Seeded replay

Select **Preview seeded replay** or open a solver lab result. Press Space to
play or pause, Left / Right to step, Home / End to jump, or click the timeline.
**Save replay** adds the round to the Replays tab in `.simplegames/replays/`.

```bash
uv run python play.py minesweeper --solver csp_solver --seed 42 --record demo.json
uv run python -m hub --verify demo.json
uv run python -m hub --replay demo.json
```

Recording runs one automated round of 2048, Minesweeper or the 2D cube.
It does not capture manual input. A file stores the seed, strategy, opening,
result and a checksum of the playback steps. The viewer regenerates the round
and reports a mismatch if the engine or file has changed. Probability may
apply several deductions in a single playback step. Replay files created
by the CLI appear in the library when saved in `.simplegames/replays/`.

## Updating previews

`make catalog` regenerates [CATALOG.md](CATALOG.md) from `hub/catalog.py`.
Run `uv run python -m hub.capture` to refresh the 24 non-OpenGL previews,
or pass game names to update selected previews. Use
`uv run python -m hub.capture rubiks-3d` on an OpenGL display for the
remaining preview. Capture runs in a temporary copy with a simulated clock.

## 🛠️ Tech Stack

- **[PyGame](https://www.pygame.org/)** for interactive game interfaces.
- **[Flask](https://flask.palletsprojects.com/)** for hosting the AI-based 2048 solver.
- **HTTP Client** to communicate with the AI solver for 2048.

## 🤖 AI-Generated Code

This project is also a showcase of **AI-assisted development**. Over 90% of the code was generated using tools like **GitHub Copilot**, **OpenAI**, and **Claude**. These tools helped streamline everything from game logic to integrating AI features, making SimpleGames a testament to the power of AI in coding.

## 🛠️ Installation

1. **Clone the Repository:**
   ```bash
   git clone https://github.com/muonium-ai/simplegames.git
   cd simplegames/python
   ```

2. **Install Dependencies:**

   Using [`uv`](https://docs.astral.sh/uv/) (recommended — fast, lockfile-backed):
   ```bash
   uv sync
   ```
   This creates a `.venv/` and installs everything declared in `pyproject.toml`.
   Add `--extra solvers` if you want the heavier numba/pandas extras used by
   the 2048 solver experiments and the minesweeper v2 generators.

   Alternatively, install the core dependencies with pip in a Python 3.10+ virtual environment.
   ```bash
   python -m pip install -r requirements.txt
   ```

3. **Run the Games:**

   With `uv` you don't have to activate the venv — `uv run` does it for you.
   Run any game by giving the path to its main script:
   ```bash
   uv run python minesweeper/minesweeper.py
   uv run python 2048/2048.py
   uv run python tetris/tetris.py
   uv run python chess/chess_player.py path/to/your_game.pgn
   ```
   2048 AI Solver (starts Flask server):
   ```bash
   uv run python 2048/2048_server.py
   ```
   Solver clients can use the Flask API to start a board, submit moves and read its state.

## 🎮 Usage

Run `make list` to see the games. Use `uv run python play.py GAME` or
`make GAME ARGS='...'` for common options. Existing script paths still work.

```bash
make bricks ARGS="--autoplay --level 3"
uv run python play.py minesweeper --solver subset_solver --seed 42
uv run python play.py 2048 --headless --seed 7
uv run python play.py rubiks --headless --seed 42
uv run python play.py pong --headless --seconds 3
```

- `--autoplay` selects the default player. It is unavailable for chess replay,
  the 2048 server, Klondike, multi-snake and Solitaire.
- `--solver` enables autoplay and selects a strategy. Minesweeper accepts
  `probability`, `basic_solver`, `subset_solver`, `csp_solver` and `random_solver`.
  Sudoku accepts `basic_solver` and `solver_constraint`. For `chess-game`,
  choose `random` or `minimax` for both sides.
- `--seed` initializes random choices. Full replay can still depend on timing,
  user input and saved progress in graphical games.
- `--headless` runs one complete round of 2048, the 2D cube or Minesweeper
  without opening a window or touching personal bests. It prints JSON with
  the outcome, elapsed seconds, solver and game metrics. Minesweeper autoplay
  uses the 30 × 16 board with 99 mines and defaults to probability for
  `minesweeper` and `minesweeper-probability`, or random for `minesweeper-solver`.
- Other autoplay games use a timed startup check with `--headless` (five
  seconds by default). They can write their normal saves and screenshots.
  The 3D cube needs an OpenGL display, such as Xvfb on Linux.
- Use `--` before game-specific options that overlap with launcher flags,
  for example `uv run python play.py pong -- --autoplay left`.

### Engine modules

The desktop and HTTP versions of 2048 use `2048/game_2048/game.py`.
The three main Minesweeper views use `minesweeper/mine_engine.py`.
The 2D cube uses `rubiks_cube/cube_engine.py`. These engines can run without
Pygame. Shared helpers in `game_support.py` format round results and write
progress atomically using the existing JSON paths and keys.

### Controls

- **Minesweeper**: Left-click to uncover tiles, and right-click to mark mines.
- **2048**: Use arrow keys to move tiles and combine them. Try enabling the AI solver to watch the AI solve 2048 in real-time!

## Testing

Run `make test` after installing with uv, or `make test PY=python` in a pip
virtual environment. The tests use SDL's dummy video and audio drivers.

GitHub Actions also runs `TIMEOUT_SECS=3 ./play-all-auto.sh` under Xvfb
with software OpenGL. Each game passes the startup check if it exits cleanly
or reaches its time limit. A failed game makes the launcher exit with status 1
after the remaining games run. This check covers startup only.

## 🌐 Contributing

Contributions are welcome! If you have ideas, bug fixes, or new features, please feel free to:

1. Fork the repository.
2. Create a new branch (`feature/your-feature`).
3. Commit changes and open a pull request.

Check out the [CONTRIBUTING.md](CONTRIBUTING.md) for more details.

## 📝 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

We hope you enjoy SimpleGames! Dive into the code, play around with the games, and join us in expanding this open-source project. Let’s have some fun with Python and AI! 🚀


## TODO

1. Test the code in linux and mac and fix their issues
2. Remove codes which are not used anymore as code is in git repo in history
3. Expand deterministic replay to additional game engines
