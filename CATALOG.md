# SimpleGames

Open the desktop library with `make hub`. Use Escape to leave most games. Run the commands below from the project root.

## Arcade

| Preview | Game and controls |
| --- | --- |
| <img src="catalog/bricks.png" width="240" alt="Bricks"> | **[Bricks](bricks/bricks.py)** <br>Choose a mode and level. Press Space to launch and use Left / Right to move the paddle. <br><br>`uv run python play.py bricks` |
| <img src="catalog/tetris.png" width="240" alt="Tetris"> | **[Tetris](tetris/tetris.py)** <br>Use arrows to move and rotate. Space drops the piece. P pauses and R restarts. <br><br>`uv run python play.py tetris` |
| <img src="catalog/snake.png" width="240" alt="Snake"> | **[Snake](snake/snake.py)** <br>Select manual play and steer with the arrows. Eat the red food and avoid the walls and your tail. <br><br>`uv run python play.py snake` |
| <img src="catalog/flappybird.png" width="240" alt="Flappy Bird"> | **[Flappy Bird](flappybird/flappy_bird.py)** <br>Pick a level and tap Space to fly through the gaps. Space restarts after a crash. <br><br>`uv run python play.py flappybird` |
| <img src="catalog/asteroid.png" width="240" alt="Asteroid"> | **[Asteroid](asteroid/asteroid.py)** <br>Rotate with Left / Right, thrust with Up and fire with Space. <br><br>`uv run python play.py asteroid` |
| <img src="catalog/pong.png" width="240" alt="Pong"> | **[Pong](pong/pong.py)** <br>Use W / S for the left paddle and Up / Down for the right. P pauses and R resets. <br><br>`uv run python play.py pong` |
| <img src="catalog/spaceinvaders.png" width="240" alt="Space Invaders"> | **[Space Invaders](spaceinvaders/spaceinvaders.py)** <br>Press Space to start and shoot. Move with Left / Right. A starts autoplay and Q quits. <br><br>`uv run python play.py spaceinvaders` |

## Puzzles

| Preview | Game and controls |
| --- | --- |
| <img src="catalog/2048.png" width="240" alt="2048"> | **[2048](2048/2048.py)** <br>Use the arrow keys to slide all tiles. Equal tiles merge once per move. <br><br>`uv run python play.py 2048` |
| <img src="catalog/grid-maze.png" width="240" alt="Grid Maze"> | **[Grid Maze](mazes/grid_maze.py)** <br>Use the arrows to find the exit. Press S to see the shortest path. <br><br>`uv run python play.py grid-maze` |
| <img src="catalog/rubiks.png" width="240" alt="Cube Solver"> | **[Cube Solver](rubiks_cube/rubiks_cube.py)** <br>Press R to scramble the cube and S to solve it. Follow the moves on the left. <br><br>`uv run python play.py rubiks` |
| <img src="catalog/minesweeper.png" width="240" alt="Minesweeper"> | **[Minesweeper](minesweeper/minesweeper.py)** <br>Pick a difficulty. Click to open, right-click to flag, or press both buttons on a clue. R restarts. <br><br>`uv run python play.py minesweeper` |
| <img src="catalog/hex-maze.png" width="240" alt="Hex Maze"> | **[Hex Maze](mazes/hexagonal_maze.py)** <br>Use Q, W, E, A, S and D to move in six directions. Click Solve to see the route. <br><br>`uv run python play.py hex-maze` |
| <img src="catalog/sudoku.png" width="240" alt="Sudoku Solver"> | **[Sudoku Solver](sudoku/main.py)** <br>Choose a solver and watch it fill the grid. The window closes when the solver finishes. <br><br>`uv run python play.py sudoku --autoplay` |
| <img src="catalog/rubiks-3d.png" width="240" alt="3D Cube"> | **[3D Cube](rubiks_cube/rubiks_cube_3d.py)** <br>Drag to orbit. Turn faces with R, L, U, D, F or B. Use the buttons to scramble and solve. Requires OpenGL. <br><br>`uv run python play.py rubiks-3d` |
| <img src="catalog/minesweeper-probability.png" width="240" alt="Mine Odds"> | **[Mine Odds](minesweeper/minesweeper_with_probability.py)** <br>Click to reveal or right-click to flag. Read the estimated risks on hidden squares. H gives a hint. <br><br>`uv run python play.py minesweeper-probability` |
| <img src="catalog/minesweeper-solver.png" width="240" alt="Mine Solvers"> | **[Mine Solvers](minesweeper/minesweeper_with_solver.py)** <br>Select a solver for automatic play. In manual mode, click to reveal or right-click to place a flag. <br><br>`uv run python play.py minesweeper-solver` |

## Strategy

| Preview | Game and controls |
| --- | --- |
| <img src="catalog/chess-autoplay.png" width="240" alt="Chess Autoplay"> | **[Chess Autoplay](chess/chess_autoplay.py)** <br>Watch both sides play automatically. Press Escape to end the match. <br><br>`uv run python play.py chess-autoplay` |
| <img src="catalog/chess.png" width="240" alt="Chess Replay"> | **[Chess Replay](chess/chess_player.py)** <br>Watch the bundled sample PGN move by move. Use make chess PGN=your-file.pgn for another game. <br><br>`uv run python play.py chess chess/sample.pgn` |
| <img src="catalog/chess-game.png" width="240" alt="Chess Engines"> | **[Chess Engines](chess-game/main.py)** <br>Choose random or minimax to play both sides. Space pauses the desktop match. <br><br>`uv run python -m hub.match --engine minimax` |

## Cards

| Preview | Game and controls |
| --- | --- |
| <img src="catalog/blackjack.png" width="240" alt="Blackjack"> | **[Blackjack](card_games/blackjack/blackjack.py)** <br>Click Hit to draw another card or Stand to finish. Choose Restart for a new hand. <br><br>`uv run python play.py blackjack` |
| <img src="catalog/klondike.png" width="240" alt="Klondike"> | **[Klondike](card_games/klondike/klondike.py)** <br>Click the stock to deal. Click a card or stack, then click a destination to move it. <br><br>`uv run python play.py klondike` |
| <img src="catalog/solitaire.png" width="240" alt="Solitaire"> | **[Solitaire](card_games/solitaire/Solitaire.py)** <br>Click the stock to draw and drag cards onto piles. Use Reset for a new deal. <br><br>`uv run python play.py solitaire` |

## Simulation

| Preview | Game and controls |
| --- | --- |
| <img src="catalog/genetic-car.png" width="240" alt="Genetic Cars"> | **[Genetic Cars](genetic_car/genetic_car.py)** <br>Click a car to follow it. Backspace releases the camera. Tab changes speed and Space pauses. <br><br>`uv run python play.py genetic-car` |
| <img src="catalog/gameoflife.png" width="240" alt="Game of Life"> | **[Game of Life](gameoflife/gameoflife.py)** <br>Click cells or add a pattern, then click Start. Space pauses the simulation and R resets it. <br><br>`uv run python play.py gameoflife` |
| <img src="catalog/multi-snake.png" width="240" alt="Multi-Snake"> | **[Multi-Snake](snake/multi-snake.py)** <br>Click Small for four snakes or Large for ten. Watch the AI snakes compete for food. <br><br>`uv run python play.py multi-snake` |
