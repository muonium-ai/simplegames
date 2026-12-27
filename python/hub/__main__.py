import argparse
import os
from pathlib import Path

from .rounds import load_record


def main():
    parser = argparse.ArgumentParser(description="SimpleGames desktop library")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--replay", type=Path, help="open a saved round")
    mode.add_argument("--verify", type=Path, help="verify a replay without a display")
    args = parser.parse_args()
    if args.replay or args.verify:
        try:
            data, frames = load_record(args.replay or args.verify)
        except (OSError, ValueError, RuntimeError) as exc:
            parser.error(str(exc))
        if args.verify:
            print(f"Verified {data['game']} / seed {data['metrics']['seed']} / {len(frames)} frames / {data['outcome']}")
            return
    os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
    import pygame as pg
    from .app import Hub
    from .ui import SIZE, font
    from .viewer import Viewer

    # Initialize the SDL timer as well as video so replay playback advances.
    pg.init()
    try:
        pg.display.set_caption("SimpleGames")
        app = Hub(pg.display.set_mode(SIZE))
        if args.replay:
            app.tab = 2
            app.viewer = Viewer(data, frames, saved=True)
        app.run()
    finally:
        font.cache_clear()
        pg.quit()


if __name__ == "__main__":
    main()
