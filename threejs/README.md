# SimpleGames for Three.js

From this directory, run `npm ci` and `npm run dev` with Node.js 22.12 or newer. Open the address Vite prints in a WebGL 2 browser. The games run locally without a Python process.

## Playing

The library supports search, categories, random selection and favorites stored in the current browser. Each game has its own instructions and on-screen controls. Use **P** to pause and **Esc** to return to the library. **Restart** repeats the initial setup. **New seed** changes it. Copy the game URL to share the initial seed and mode. A URL does not save progress or include an imported chess game.

| Category | Games |
| --- | --- |
| Arcade | Asteroid, Bricks, Flappy Bird, Pong, Snake, Space Invaders, Tetris |
| Puzzles | 2048, 3D Cube, Cube Solver, Grid Maze, Hex Maze, Minesweeper, Mine Odds, Mine Solvers, Sliding Puzzle, Sudoku |
| Strategy | Chess Replay, Chess Engines, Chess Autoplay |
| Cards | Blackjack, Klondike, Solitaire |
| Simulation | Game of Life, Genetic Cars, Multi-Snake |

These are independent adaptations. Level layouts, physics, random sequences and solver decisions can differ from the desktop versions. The cube solver reverses the recorded scramble and turns. Mine Odds displays estimates. Chess uses chess.js for legal moves, with automatic queen promotion for manual play. The desktop solver benchmark, saved replay library and 2048 HTTP service remain in [python](../python/).

## Development

- `npm test` checks the game rules and seeded runs.
- `npm run build` creates a static site in `dist/`. Use `npm run preview` to serve the build.
- `npm run smoke` opens all 26 routes in headless Chrome, exercises controls and checks rendering and mobile layout. Screenshots go to `test-results/`.
- `npm run covers` regenerates the library art from the Three.js scenes in `src/covers.js`.

The two browser scripts use locally installed Chrome or Chromium. Set `CHROME_PATH` to the executable if it is outside the standard macOS or Linux locations.

The library reads game metadata from `src/catalog.js`. Selecting a game loads the factories in `src/library.js` and the shared renderer in `src/stage.js`. Game modules use logical board coordinates and receive input and fixed simulation steps from `src/main.js`.
