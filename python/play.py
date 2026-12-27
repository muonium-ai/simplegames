"""One command line for the games, including display-free engine runs."""
import argparse
import os
from pathlib import Path
import random
import runpy
import subprocess
import sys

from hub.rounds import record, run_round, save_record

ROOT = Path(__file__).resolve().parent
GAMES = {
    "2048": "2048/2048.py",
    "2048-server": "2048/2048_server.py",
    "asteroid": "asteroid/asteroid.py",
    "blackjack": "card_games/blackjack/blackjack.py",
    "bricks": "bricks/bricks.py",
    "chess": "chess/chess_player.py",
    "chess-autoplay": "chess/chess_autoplay.py",
    "chess-game": "chess-game/main.py",
    "flappybird": "flappybird/flappy_bird.py",
    "gameoflife": "gameoflife/gameoflife.py",
    "genetic-car": "genetic_car/genetic_car.py",
    "grid-maze": "mazes/grid_maze.py",
    "hex-maze": "mazes/hexagonal_maze.py",
    "klondike": "card_games/klondike/klondike.py",
    "minesweeper": "minesweeper/minesweeper.py",
    "minesweeper-probability": "minesweeper/minesweeper_with_probability.py",
    "minesweeper-solver": "minesweeper/minesweeper_with_solver.py",
    "multi-snake": "snake/multi-snake.py",
    "pong": "pong/pong.py",
    "rubiks": "rubiks_cube/rubiks_cube.py",
    "rubiks-3d": "rubiks_cube/rubiks_cube_3d.py",
    "snake": "snake/snake.py",
    "solitaire": "card_games/solitaire/Solitaire.py",
    "spaceinvaders": "spaceinvaders/spaceinvaders.py",
    "sudoku": "sudoku/main.py",
    "tetris": "tetris/tetris.py",
}
MANUAL = {"chess", "2048-server", "klondike", "multi-snake", "solitaire"}
AUTOMATIC = {"chess-autoplay", "gameoflife", "genetic-car"}
MINES = {"minesweeper", "minesweeper-solver", "minesweeper-probability"}


def autoplay_args(game, solver):
    """Translate the common flags into the existing scripts' native arguments."""
    if game in MANUAL:
        raise ValueError(f"{game} has no autoplay mode")
    if game in MINES:
        from minesweeper.mine_engine import SOLVERS
        solver = solver or ("random_solver" if game == "minesweeper-solver" else "probability")
        if solver == "probability":
            return "minesweeper-probability", ["--autoplay"]
        if solver not in SOLVERS:
            raise ValueError(f"Choose probability or one of {', '.join(SOLVERS)}")
        return "minesweeper-solver", ["--solver", solver]
    if game == "sudoku":
        return game, ["--solver", solver or "basic_solver"]
    if game == "chess-game":
        engine = solver or "minimax"
        return game, ["--white", engine, "--black", engine, "--delay", "0"]
    if solver:
        raise ValueError(f"{game} has no selectable solver")
    if game in AUTOMATIC:
        return game, []
    return game, ["--autoplay", "both"] if game == "pong" else ["--autoplay"]


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("game", choices=sorted(GAMES))
    parser.add_argument("--autoplay", action="store_true", help="enable automatic play")
    parser.add_argument("--solver", help="select a Minesweeper, Sudoku or chess-game solver")
    parser.add_argument("--seed", type=int, help="initialize random choices")
    parser.add_argument("--headless", action="store_true",
                        help="one 2048, rubiks or Minesweeper round, or a bounded autoplay smoke test")
    parser.add_argument("--seconds", type=int, help="smoke test duration (default 5)")
    parser.add_argument("--record", type=Path, help="save a seeded headless round to a new JSON file")
    options, extra = parser.parse_known_args()
    if options.record:
        if options.game not in MINES | {"2048", "rubiks"}:
            parser.error("Recording supports 2048, Minesweeper and rubiks")
        options.headless = True
    if extra[:1] == ["--"]:
        extra = extra[1:]
    game = options.game
    args = []
    if options.autoplay or options.headless or options.solver is not None:
        try:
            game, args = autoplay_args(game, options.solver)
        except ValueError as error:
            parser.error(str(error))

    native = game in MINES or game in {"2048", "rubiks"}
    if options.seconds is not None and (options.seconds < 1 or native or not options.headless):
        parser.error("--seconds requires a positive duration and a headless smoke test")
    if options.headless and native:
        if extra:
            parser.error(f"Unsupported engine options: {extra}")
        seed = options.seed if options.seed is not None else random.randrange(2**32)
        solver_name = args[1] if game == "minesweeper-solver" else None
        if options.record:
            data, _, stats = record(game, seed, solver_name)
            try:
                save_record(options.record, data)
            except OSError as error:
                parser.error(str(error))
        else:
            stats = run_round(game, seed, solver_name)
        stats.report(as_json=True)
        return 0

    if options.headless:
        # Bound games that normally wait for ESC, including ones stuck in startup.
        env = dict(os.environ, SDL_AUDIODRIVER="dummy")
        if game != "rubiks-3d":
            env["SDL_VIDEODRIVER"] = "dummy"
        elif not env.get("DISPLAY"):
            parser.error("rubiks-3d needs OpenGL. Run under xvfb-run on Linux.")
        command = [sys.executable, __file__, game]
        if options.seed is not None:
            command.extend(["--seed", str(options.seed)])
        try:
            return subprocess.run(command + ["--"] + args + extra, env=env,
                                  timeout=options.seconds or 5).returncode
        except subprocess.TimeoutExpired:
            print(f"[{game}] reached smoke test time limit")
            return 0

    if options.seed is not None:
        random.seed(options.seed)
        if game == "genetic-car":
            import numpy as np
            np.random.seed(options.seed % 2**32)
        if game in MINES:
            args.extend(["--seed", str(options.seed)])

    script = ROOT / GAMES[game]
    sys.path.insert(0, str(script.parent))
    sys.argv = [str(script), *args, *extra]
    runpy.run_path(str(script), run_name="__main__")
    return 0


if __name__ == "__main__":
    sys.exit(main())
