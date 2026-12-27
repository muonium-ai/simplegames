"""Metadata shared by the desktop library and generated Markdown catalog."""
from dataclasses import dataclass

from play import GAMES, MANUAL, ROOT


@dataclass(frozen=True)
class Entry:
    name: str
    group: str
    controls: str


GALLERY = {
    "2048": Entry("2048", "Puzzles", "Use the arrow keys to slide all tiles. Equal tiles merge once per move."),
    "bricks": Entry("Bricks", "Arcade", "Choose a mode and level. Press Space to launch and use Left / Right to move the paddle."),
    "grid-maze": Entry("Grid Maze", "Puzzles", "Use the arrows to find the exit. Press S to see the shortest path."),
    "tetris": Entry("Tetris", "Arcade", "Use arrows to move and rotate. Space drops the piece. P pauses and R restarts."),
    "chess-autoplay": Entry("Chess Autoplay", "Strategy", "Watch both sides play automatically. Press Escape to end the match."),
    "rubiks": Entry("Cube Solver", "Puzzles", "Press R to scramble the cube and S to solve it. Follow the moves on the left."),
    "minesweeper": Entry("Minesweeper", "Puzzles", "Pick a difficulty. Click to open, right-click to flag, or press both buttons on a clue. R restarts."),
    "snake": Entry("Snake", "Arcade", "Select manual play and steer with the arrows. Eat the red food and avoid the walls and your tail."),
    "blackjack": Entry("Blackjack", "Cards", "Click Hit to draw another card or Stand to finish. Choose Restart for a new hand."),
    "flappybird": Entry("Flappy Bird", "Arcade", "Pick a level and tap Space to fly through the gaps. Space restarts after a crash."),
    "asteroid": Entry("Asteroid", "Arcade", "Rotate with Left / Right, thrust with Up and fire with Space."),
    "hex-maze": Entry("Hex Maze", "Puzzles", "Use Q, W, E, A, S and D to move in six directions. Click Solve to see the route."),
    "pong": Entry("Pong", "Arcade", "Use W / S for the left paddle and Up / Down for the right. P pauses and R resets."),
    "spaceinvaders": Entry("Space Invaders", "Arcade", "Press Space to start and shoot. Move with Left / Right. A starts autoplay and Q quits."),
    "klondike": Entry("Klondike", "Cards", "Click the stock to deal. Click a card or stack, then click a destination to move it."),
    "solitaire": Entry("Solitaire", "Cards", "Click the stock to draw and drag cards onto piles. Use Reset for a new deal."),
    "sudoku": Entry("Sudoku Solver", "Puzzles", "Choose a solver and watch it fill the grid. The window closes when the solver finishes."),
    "rubiks-3d": Entry("3D Cube", "Puzzles", "Drag to orbit. Turn faces with R, L, U, D, F or B. Use the buttons to scramble and solve. Requires OpenGL."),
    "genetic-car": Entry("Genetic Cars", "Simulation", "Click a car to follow it. Backspace releases the camera. Tab changes speed and Space pauses."),
    "gameoflife": Entry("Game of Life", "Simulation", "Click cells or add a pattern, then click Start. Space pauses the simulation and R resets it."),
    "multi-snake": Entry("Multi-Snake", "Simulation", "Click Small for four snakes or Large for ten. Watch the AI snakes compete for food."),
    "chess": Entry("Chess Replay", "Strategy", "Watch the bundled sample PGN move by move. Use make chess PGN=your-file.pgn for another game."),
    "chess-game": Entry("Chess Engines", "Strategy", "Choose random or minimax to play both sides. Space pauses the desktop match."),
    "minesweeper-probability": Entry("Mine Odds", "Puzzles", "Click to reveal or right-click to flag. Read the estimated risks on hidden squares. H gives a hint."),
    "minesweeper-solver": Entry("Mine Solvers", "Puzzles", "Select a solver for automatic play. In manual mode, click to reveal or right-click to place a flag."),
}
GROUPS = ("All", "Arcade", "Puzzles", "Strategy", "Cards", "Simulation")
RECORDABLE = {"2048", "rubiks", "minesweeper", "minesweeper-probability", "minesweeper-solver"}


def arguments(game, solver=None, auto=False):
    if game == "chess":
        return ["play.py", game, "chess/sample.pgn"]
    if game == "chess-game":
        return ["-m", "hub.match", "--engine", solver or "minimax"]
    args = ["play.py", game]
    if solver:
        args.extend(["--solver", solver])
    elif auto and game not in MANUAL:
        args.append("--autoplay")
    return args


def markdown():
    if set(GALLERY) != set(GAMES) - {"2048-server"}:
        raise ValueError("Catalog differs from the playable targets")
    lines = ["# SimpleGames", "", "Open the desktop library with `make hub`. "
             "Use Escape to leave most games. Run the commands below from the project root.", ""]
    for group in GROUPS[1:]:
        lines.extend([f"## {group}", "", "| Preview | Game and controls |", "| --- | --- |"])
        for key, item in GALLERY.items():
            if item.group != group:
                continue
            if not (ROOT / "catalog" / f"{key}.png").is_file():
                raise FileNotFoundError(key)
            command = " ".join(arguments(key, auto=key == "sudoku"))
            lines.append(f'| <img src="catalog/{key}.png" width="240" alt="{item.name}"> '
                         f'| **[{item.name}]({GAMES[key]})** <br>{item.controls} '
                         f'<br><br>`uv run python {command}` |')
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    (ROOT / "CATALOG.md").write_text(markdown(), encoding="utf-8")
