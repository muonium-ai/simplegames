# SimpleGames

This repository contains two playable collections. Run the commands for either one from the repository root.

## Browser games

The [Three.js library](threejs/) includes all 25 desktop catalog entries and the separate sliding puzzle. Use Node.js 22.12 or newer and a WebGL 2 browser.

```sh
cd threejs
npm ci
npm run dev
```

Open the local address printed by Vite. Search by title, filter by category, or star favorites. Each game shows its controls next to the board. **P** pauses and **Esc** returns to the library.

Choose **Orbit** or **Pan** below the board to move the camera. Select **Play** to resume board input. Choose **Record MP4** and then **Stop & save** to [export a silent 1080p video at 24 fps](threejs/README.md#camera-and-mp4-recording).

## Desktop games

The [original project](python/README.md) includes the Pygame launcher, solver comparisons, saved replays and the [illustrated catalog](python/CATALOG.md).

```sh
cd python
uv sync --locked
make hub
```

See the [MIT license](python/LICENSE).
