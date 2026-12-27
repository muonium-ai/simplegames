"""Capture rendered game frames in a disposable checkout without touching saves."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from play import GAMES, ROOT

# Frame numbers refer to display presentations, not elapsed real time.
FRAMES = {
    "2048": 85, "asteroid": 175, "blackjack": 2, "bricks": 138, "chess": 9,
    "chess-autoplay": 2, "chess-game": 1, "flappybird": 52, "gameoflife": 4,
    "genetic-car": 42, "grid-maze": 90, "hex-maze": 48, "klondike": 2,
    "minesweeper": 4, "minesweeper-probability": 12, "minesweeper-solver": 75,
    "multi-snake": 36, "pong": 52, "rubiks": 3, "rubiks-3d": 42, "snake": 330,
    "solitaire": 2, "spaceinvaders": 44, "sudoku": 4, "tetris": 1160,
}


def capture(name, output):
    import pygame
    import play

    frame = 0
    ticks = 0

    class Clock:
        def tick(self, fps=60):
            nonlocal ticks
            self.dt = max(1, round(1000 / (fps or 60)))
            ticks += self.dt
            return self.dt

        def get_time(self):
            return getattr(self, "dt", 16)

        def get_fps(self):
            return 1000 / self.get_time()

    pygame.time.Clock = Clock
    pygame.time.get_ticks = lambda: ticks
    if name == "rubiks-3d":
        create = pygame.display.set_mode
        pygame.display.set_mode = lambda size, flags: create(size, flags | pygame.HIDDEN)

    def present(*args, **kwargs):
        nonlocal frame
        frame += 1
        screen = pygame.display.get_surface()
        if frame >= FRAMES[name]:
            w, h = screen.get_size()
            if name == "rubiks-3d":
                from OpenGL.GL import glReadPixels, GL_RGB, GL_UNSIGNED_BYTE
                pixels = glReadPixels(0, 0, w, h, GL_RGB, GL_UNSIGNED_BYTE)
                screen = pygame.image.frombytes(pixels, (w, h), "RGB", True)
            scale = min(1, 720 / max(w, h))
            image = pygame.transform.smoothscale(screen, (round(w*scale), round(h*scale)))
            pygame.image.save(image, str(output))
            raise SystemExit(0)

        def click(pos):
            pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=1))

        if name == "rubiks-3d" and frame == 1:
            click((400, 300))
            pygame.event.post(pygame.event.Event(pygame.MOUSEMOTION, pos=(328, 354)))
            pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1))
        if name == "flappybird" and frame in (8, 42):
            pygame.event.post(pygame.event.Event(pygame.USEREVENT + 1))
        if name == "multi-snake" and frame == 1:
            click((300, 225))
        if name == "minesweeper":
            if frame == 1:
                click((320, 325))
            if frame == 2:
                for x, y in [(480, 320), (200, 220), (730, 450)]:
                    click((x, y))
        if name == "gameoflife" and frame == 1:
            pygame.mouse.get_pos = lambda: (60, screen.get_height()-30)
            for _ in range(55):
                click(pygame.mouse.get_pos())

    pygame.display.flip = pygame.display.update = present
    if name == "chess-game":
        from hub.match import show_match
        show_match(seed=42)
        return
    args = ["play.py", name, "--seed", "11" if name == "blackjack" else "42"]
    if name == "chess":
        args.append("chess/sample.pgn")
    elif name == "minesweeper-solver":
        args.extend(["--solver", "csp_solver"])
    elif name not in play.MANUAL | {"minesweeper", "blackjack"}:
        args.append("--autoplay")
    sys.argv = args
    play.main()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("games", nargs="*")
    parser.add_argument("--frame", type=Path, help=argparse.SUPPRESS)
    options = parser.parse_args()
    if options.frame:
        capture(options.games[0], options.frame)
        return
    names = options.games or [k for k in FRAMES if k != "rubiks-3d"]
    if set(names) - FRAMES.keys():
        parser.error("Unknown game or service")
    dest = ROOT / "catalog"
    dest.mkdir(exist_ok=True)
    with TemporaryDirectory() as directory:
        stage = Path(directory) / "games"
        ignore = shutil.ignore_patterns(".git", ".venv", "__pycache__", "screenshots",
                                        "saved_*.json", "tickets", "catalog", ".simplegames")
        stage.mkdir()
        for item in {"hub", "play.py", "game_support.py", *(p.split("/")[0] for p in GAMES.values())}:
            src = ROOT / item
            if src.is_dir():
                shutil.copytree(src, stage / item, ignore=ignore)
            else:
                shutil.copy(src, stage)
        for name in names:
            env = dict(os.environ, SDL_AUDIODRIVER="dummy", PYGAME_HIDE_SUPPORT_PROMPT="1")
            if name != "rubiks-3d":
                env["SDL_VIDEODRIVER"] = "dummy"
            out = stage / f"{name}.png"
            subprocess.run([sys.executable, "-m", "hub.capture", name, "--frame", str(out)],
                           cwd=stage, env=env, check=True, timeout=20, stdout=subprocess.DEVNULL)
            shutil.copy(out, dest / out.name)
            print(name, flush=True)


if __name__ == "__main__":
    main()
