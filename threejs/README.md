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

## Fullscreen

Select the expand icon at the top right of the board or press **Shift+Enter**. Press **Esc** once to leave fullscreen and again to return to the library. Browsers that restrict native fullscreen use a window-filling view.

Use **Controls** to show the game buttons. **Camera & video** (labeled **Tools** on phones) opens the camera and recording panel. Switching views preserves the current round, camera settings and recording.

## Camera and MP4 recording

Choose a mode below the board. Camera controls work during play, while paused and during recording.

- **Play** sends board gestures to the game. Hold Alt (Option on Mac) and drag to orbit temporarily. In 3D Cube, a regular drag rotates the cube itself.
- **Orbit** lets you drag left or right to circle the board and up or down to change the tilt. You can travel a full 360° around the scene, including underneath it.
- **Pan** lets you drag the view in any direction. In Orbit mode, Shift-drag or right-drag also pans.
- In either camera mode, use a wheel or pinch to zoom. Drag with two fingers to pan. The sliders give precise control over orbit, tilt, roll and zoom.
- **Reset view** restores the opening framing without restarting the game. Select **Play** to interact with the board again. The simulation keeps running in camera modes unless you pause it.

1. Open a game and choose **Record MP4** below the board. Wait for the recording timer.
2. Play or start autoplay. The board fits the widescreen capture area. All camera moves appear in the video.
3. Choose **Stop & save** to download the MP4. The link below the controls lets you download it again until you leave the game or start another recording.

Videos are silent, 1920 × 1080 at a constant 24 fps. Only the rendered scene is recorded. Menu controls, the pointer and pause overlays stay out of the video. The game continues recording a still board while paused. Switching tabs or returning to the library ends the recording. Save before closing the page.

Encoding runs locally in memory using WebCodecs and Mediabunny. Use a recent Chrome or Edge browser on localhost or HTTPS. The browser needs an H.264 encoder or, as a fallback, a VP9 encoder. The simulation advances five 120 Hz steps per video frame. On slower devices, live play may slow down while recording. The timer shows the video duration. Longer clips require more memory.

## Development

- `npm test` checks the game rules and seeded runs.
- `npm run build` creates a static site in `dist/`. Use `npm run preview` to serve the build.
- `npm run smoke` opens all 26 routes in headless Chrome, exercises controls and checks rendering and mobile layout. Screenshots go to `test-results/`.
- `npm run video` records each game in Chrome and verifies the downloaded clips using `ffmpeg` and `ffprobe`. Use `npm run video -- snake 2048` for specific games.
- `npm run covers` regenerates the library art from the Three.js scenes in `src/covers.js`.

The browser scripts use locally installed Chrome or Chromium. Set `CHROME_PATH` to the executable if it is outside the standard macOS or Linux locations.

The library reads game metadata from `src/catalog.js`. Selecting a game loads the factories in `src/library.js` and the shared renderer in `src/stage.js`. Game modules use logical board coordinates and receive input and fixed simulation steps from `src/main.js`.
