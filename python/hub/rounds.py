"""Engine-only rounds shared by the CLI, comparisons and visual replay."""
from dataclasses import asdict
from importlib import import_module
import json
from pathlib import Path
import time
import zlib

from game_support import RoundStats
from minesweeper.mine_engine import Board, CellState, ProbabilityBoard, SOLVERS

STRATEGIES = ("probability", "basic_solver", "subset_solver", "csp_solver", "random_solver")
REPLAYS = Path(__file__).resolve().parents[1] / ".simplegames" / "replays"


def run_round(game, seed, solver_name=None, *, center=False, observe=None):
    """With center=True, all strategies get the same opening and mine placement."""
    if game == "2048":
        engine = import_module("2048.game_2048.game").Game2048
    elif game == "rubiks":
        from rubiks_cube.cube_engine import Cube
    elif game not in ("minesweeper-probability", "minesweeper-solver"):
        raise ValueError("Unsupported replay game")
    start = time.monotonic()
    if game == "2048":
        board = engine(seed=seed)
        if observe:
            observe(board, "Start")
        while not board.has_won():
            direction = board.pick_move()
            if direction is None:
                break
            board.move(direction)
            if observe:
                observe(board, direction.title())
        won = board.has_won()
        metrics = board.metrics()
    elif game == "rubiks":
        cube = Cube(seed)
        cube.scramble()
        if observe:
            observe(cube, "Scrambled")
        solution = cube.solution()
        for move in solution:
            cube.apply_move(move)
            if observe:
                observe(cube, move)
        if not cube.is_solved():
            raise RuntimeError("Cube solution did not restore the solved state")
        won = True
        metrics = {"moves": len(solution)}
    else:
        probability = game == "minesweeper-probability"
        if probability:
            solver_name = "probability"
            board = ProbabilityBoard(seed=seed)
        else:
            board = Board(seed=seed)
            solver = board.load_solver(solver_name)
        if observe:
            observe(board, "Start")
        # The other four strategies already open at the center. Do not consume
        # a random choice before placement or the mine layouts would differ.
        if center and solver_name == "random_solver":
            board.play(board.GRID_WIDTH // 2, board.GRID_HEIGHT // 2)
            if observe:
                observe(board, "Center")
        while not board.game_over:
            before = board.total_moves
            if probability:
                board.autoplay_step()
                label = "Probability"
            else:
                move = solver.next_move()
                if move is None:
                    raise RuntimeError("Solver stopped before completing the board")
                board.play(*move)
                label = f"{move[2].title()}  {move[0]+1}, {move[1]+1}"
            if board.total_moves == before and not board.game_over:
                raise RuntimeError(f"{solver_name} stalled on seed {seed}")
            if observe:
                observe(board, label)
        won = board.victory
        metrics = board.metrics()
    return RoundStats(game, "WIN" if won else "LOSS", time.monotonic() - start,
                      {**metrics, "seed": seed}, solver_name)


def mine_game(strategy):
    return "minesweeper-probability" if strategy == "probability" else "minesweeper-solver"


def snapshot(board, label):
    if isinstance(board, Board):
        cells = "".join(
            "?" if c.state == CellState.HIDDEN else "F" if c.state == CellState.FLAGGED
            else "*" if c.is_mine else str(c.neighbor_mines)
            for row in board.grid for c in row
        )
        return label, cells, f"{board.mines_remaining} mines left"
    if hasattr(board, "notation"):
        return label, board.notation(), "Cube net"
    return label, tuple(v for row in board.grid for v in row), f"Score {board.score:,}"


def record(game, seed, strategy=None, center=False):
    frames = []
    stats = run_round(game, seed, strategy, center=center,
                      observe=lambda board, label: frames.append(snapshot(board, label)))
    data = asdict(stats)
    del data["elapsed"]
    # Include every visible step in the check, not just the final score.
    encoded = json.dumps(frames, separators=(",", ":")).encode()
    data.update(version=1, center=center, checksum=zlib.crc32(encoded))
    return data, frames, stats


def save_record(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as file:
        json.dump(data, file, indent=2)
        file.write("\n")


def load_record(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("version") != 1:
        raise ValueError("Unknown replay format")
    metrics = data.get("metrics")
    seed = metrics.get("seed") if isinstance(metrics, dict) else None
    game, strategy = data.get("game"), data.get("solver")
    if (type(seed) is not int or type(data.get("center")) is not bool
            or strategy not in (*SOLVERS, "probability", None)
            or (game in ("2048", "rubiks") and strategy is not None)):
        raise ValueError("Invalid replay settings")
    actual, frames, _ = record(game, seed, strategy, data["center"])
    if actual != data:
        raise ValueError("Replay differs from the saved run. Check the engine version or file.")
    return actual, frames
