"""Native Pygame game library. Each launched game owns a separate process."""
from functools import lru_cache, partial
from queue import Empty, Queue
import random
import subprocess
import sys
from threading import Thread
import time

import pygame as pg

from play import MANUAL, AUTOMATIC, MINES, ROOT
from .benchmark import compare
from .catalog import arguments, GALLERY, GROUPS, RECORDABLE
from .rounds import STRATEGIES, REPLAYS, load_record, mine_game, record, save_record
from .ui import Canvas, BG, PANEL, RAISED, LINE, TEXT, MUTED, LIME, LILAC, CORAL
from .viewer import Viewer

SOLVER_CHOICES = {
    "chess-game": ("minimax", "random"),
    "sudoku": ("basic_solver", "solver_constraint"),
    **{game: STRATEGIES for game in MINES},
}
SHORT = {"probability": "Probability", "random_solver": "Random", "basic_solver": "Basic",
         "subset_solver": "Subset", "csp_solver": "CSP", "solver_constraint": "Constraint"}


@lru_cache(maxsize=64)
def preview(key, w, h):
    image = pg.image.load(str(ROOT / "catalog" / f"{key}.png")).convert()
    rect = image.get_rect().fit((0, 0, w, h))
    return pg.transform.smoothscale(image, rect.size)


class Hub(Canvas):
    def __init__(self, screen):
        super().__init__(screen)
        self.tab = 0
        self.group = 0
        self.index = 0
        self.seed = "42"
        self.replace_seed = False
        self.editing = False
        self.strategy = {key: values[0] for key, values in SOLVER_CHOICES.items()}
        self.strategy["minesweeper-solver"] = "csp_solver"
        self.replay_page = 0
        self.viewer = None
        self.child = None
        self.notice = ""
        self.rounds = 20
        self.results = None
        self.progress = None
        self.events = Queue()
        self.running = True

    @property
    def games(self):
        return [k for k, item in GALLERY.items() if not self.group or item.group == GROUPS[self.group]]

    def report(self, message):
        self.notice = message
        self.until = pg.time.get_ticks() + 4200

    def navigate(self, tab):
        self.tab = tab
        self.editing = False
        self.viewer = None
        self.notice = ""

    def back(self):
        if self.viewer:
            self.navigate(self.tab)
        elif self.editing:
            self.editing = False
        elif self.tab:
            self.navigate(0)
        else:
            self.running = False

    def change_group(self, index):
        self.group, self.index = index, 0

    def change_page(self, delta):
        if self.tab == 0:
            page = (self.index//9 + delta) % ((len(self.games)+8)//9)
            self.index = page*9
        elif self.tab == 2:
            self.replay_page = max(0, self.replay_page + delta)

    def cycle(self, key):
        choices = SOLVER_CHOICES[key]
        self.strategy[key] = choices[(choices.index(self.strategy[key])+1) % len(choices)]

    def launch(self, auto=False):
        if self.child:
            self.report("A game is running. Close its window before launching another.")
            return
        key = self.games[self.index]
        strategy = self.strategy.get(key) if auto or key in ("sudoku", "chess-game") else None
        cmd = arguments(key, strategy, auto)
        cmd.extend(["--seed", self.seed or "0"])
        self.child = subprocess.Popen([sys.executable, *cmd], cwd=ROOT)
        self.report(f"Opened {GALLERY[key].name}. Close its window to return.")

    def new_replay(self, key, seed, solver, center=False):
        if key in MINES:
            key = mine_game(solver)
        data, frames, _ = record(key, seed, solver, center)
        self.viewer = Viewer(data, frames)
        self.notice = ""

    def save(self):
        data = self.viewer.data
        name = data["solver"] or data["game"]
        path = REPLAYS / f"{time.time_ns()}-{name}-{data['metrics']['seed']}.json"
        save_record(path, data)
        self.viewer.saved = True
        self.replay_page = 0
        self.report("Saved to Replays")

    def open_replay(self, path):
        self.viewer = Viewer(*load_record(path), saved=True)

    def benchmark(self):
        if self.progress:
            return
        seed, count = int(self.seed or 0), self.rounds
        self.results = None
        self.progress = (0, count*len(STRATEGIES))

        def worker():
            try:
                results = compare(seed, count, progress=lambda i, n: self.events.put(("progress", (i, n))))
                self.events.put(("done", results))
            except Exception as exc:
                self.events.put(("error", str(exc)))

        Thread(target=worker, daemon=True).start()

    def update(self):
        if self.child and self.child.poll() is not None:
            status = self.child.returncode
            self.child = None
            self.report(f"Game exited with status {status}. See terminal output." if status else "Game closed")
        while True:
            try:
                event, value = self.events.get_nowait()
            except Empty:
                break
            if event == "progress":
                self.progress = value
            else:
                self.progress = None
                if event == "done":
                    self.results = value
                else:
                    self.report(value)

    def edit_seed(self):
        self.editing = self.replace_seed = True

    def seed_field(self, x, y):
        self.text("SEED", x, y+11, 13, MUTED, True)
        rect = (x+53, y, 158, 38)
        self.box(rect, BG, 8)
        self.box(rect, LIME if self.editing else LINE, 8, 1)
        self.text((self.seed or "0") + ("|" if self.editing else ""), x+66, y+9, 16, TEXT, mono=True)
        self.target(rect, self.edit_seed)
        self.button((x+219, y, 73, 38), "Roll", lambda: setattr(self, "seed", str(random.randrange(1000000))))

    def header(self):
        # Pixel joystick mark
        self.box((36, 43, 40, 14), LIME, 4)
        self.box((53, 26, 6, 19), LIME, 1)
        pg.draw.circle(self.screen, CORAL, (56, 25), 9)
        self.box((65, 39, 7, 4), LILAC, 1)
        self.text("SimpleGames", 89, 21, 29, TEXT, True)
        for i, (x, name) in enumerate([(418, "Library"), (548, "Solver lab"), (685, "Replays")]):
            rect = (x, 17, 121, 44)
            hover = self.target(rect, partial(self.navigate, i))
            if i == self.tab or hover:
                self.box(rect, RAISED if i == self.tab else PANEL, 11)
            self.text(name, x+60, 39, 17, LIME if i == self.tab else MUTED, True, center=True)
        self.text("1 / 2 / 3    Switch tabs", 932, 31, 14, MUTED)
        self.box((36, 78, 1068, 1), LINE, 0)

    def image(self, key, rect):
        self.box(rect, "#0a0d17", 8)
        img = preview(key, rect[2]-4, rect[3]-4)
        self.screen.blit(img, img.get_rect(center=pg.Rect(rect).center))

    def library(self):
        games = self.games
        self.text("Game library", 36, 98, 30, TEXT, True)
        self.text(f"{len(games):02} games", 261, 110, 15, LILAC, mono=True)
        pg.draw.circle(self.screen, CORAL, (583, 119), 4)
        self.text("Replay available", 596, 110, 15, MUTED)
        x = 36
        for i, name in enumerate(GROUPS):
            w = (65, 98, 99, 108, 91, 120)[i]
            self.button((x, 151, w, 36), name, partial(self.change_group, i), LILAC if i == self.group else None)
            x += w+10
        start = self.index//9*9
        for i, key in enumerate(games[start:start+9]):
            x, y = 36 + i%3*233, 204 + i//3*157
            rect = (x, y, 220, 144)
            hover = self.target(rect, partial(setattr, self, "index", start+i))
            active = self.index == start+i
            self.box(rect, RAISED if active or hover else PANEL)
            if active:
                self.box(rect, LIME, 12, 2)
            self.image(key, (x+8, y+8, 204, 96))
            self.text(GALLERY[key].name, x+14, y+113, 16, LIME if active else TEXT, True)
            if key in RECORDABLE:
                pg.draw.circle(self.screen, CORAL, (x+201, y+122), 4)
        self.text("Arrows   Select       Enter   Launch", 37, 690, 14, MUTED)
        pages = (len(games)+8)//9
        if pages > 1:
            self.button((542,680,44,36), "<", partial(self.change_page, -1))
            self.text(f"{start//9+1} / {pages}", 631, 698, 15, TEXT, center=True, mono=True)
            self.button((677,680,44,36), ">", partial(self.change_page, 1))
        key = games[self.index]
        item = GALLERY[key]
        self.box((748, 102, 356, 614))
        self.image(key, (765,119,322,188))
        self.text(item.group.upper(), 780, 327, 13, LILAC, True)
        self.text(item.name, 780, 350, 27, TEXT, True)
        self.paragraph(item.controls, 780, 393, 292, 15)
        if key in SOLVER_CHOICES:
            label = self.strategy[key]
            self.button((780, 490, 292, 38), "Solver     " + SHORT.get(label, label.title()) + "     >", partial(self.cycle, key))
        self.seed_field(780, 539)
        if key in RECORDABLE:
            self.button((780, 588, 292, 40), "Preview seeded replay", partial(
                self.new_replay, key, int(self.seed or 0), self.strategy.get(key)))
        auto = key not in MANUAL | AUTOMATIC | {"sudoku", "chess-game"}
        self.button((780, 644, 137 if auto else 292, 48), "Launch", self.launch, LIME, 17)
        if auto:
            self.button((928, 644, 144, 48), "Autoplay", partial(self.launch, True), LILAC, 17)

    def lab(self):
        self.text("Minesweeper solver lab", 36, 104, 30, TEXT, True)
        self.text("Expert   /   30 x 16   /   99 mines   /   Identical center opening for all five strategies", 37, 148, 16, MUTED)
        self.box((36, 189, 1068, 80))
        self.seed_field(58, 210)
        self.text("BOARDS", 413, 222, 13, MUTED, True)
        for i, n in enumerate((5, 10, 20, 50)):
            self.button((497+65*i, 210, 57, 38), str(n), partial(setattr, self, "rounds", n), LILAC if n == self.rounds else None)
        self.button((849, 207, 230, 44), "Running..." if self.progress else "Run comparison", self.benchmark, LIME)
        if self.progress:
            i, n = self.progress
            self.text(f"Playing round {i} of {n}", 38, 323, 22, TEXT, True)
            self.box((38, 372, 1064, 9), RAISED)
            self.box((38, 372, int(1064*i/n), 9), LIME)
        elif not self.results:
            self.text("Compare these strategies", 37, 311, 23, TEXT, True)
            for i, (title, note) in enumerate([
                ("Probability", "Clear certain cells, then pick a low-risk frontier square."),
                ("Basic", "Use each numbered clue on its own."),
                ("Subset", "Compare overlapping groups of hidden cells."),
                ("CSP", "Enumerate consistent mine placements in connected groups."),
                ("Random", "Choose a hidden square uniformly after the opening.")]):
                y = 364 + i*63
                self.box((36, y, 1068, 54))
                self.text(title, 56, y+16, 17, LILAC, True)
                self.text(note, 254, y+17, 16, TEXT)
        else:
            start, count = self.results["seed"], self.results["count"]
            self.text(f"Seeds {start} to {start+count-1}", 38, 292, 21, TEXT, True)
            self.text("Choose a square to replay that round. Green is a win, coral a loss.", 566, 297, 16, MUTED)
            for x, label in [(53, "SOLVER"), (226, "WIN RATE"), (463, "AVG OPEN"), (588, "AVG MOVES"), (725, "MEAN MS"), (839, "ROUNDS")]:
                self.text(label, x, 345, 13, MUTED, True)
            for i, row in enumerate(self.results["summary"]):
                y, name = 372 + 68*i, row["solver"]
                self.box((36, y, 1068, 60))
                self.text(SHORT[name], 53, y+19, 17, TEXT, True)
                self.box((226, y+25, 132, 10), LINE, 4)
                self.box((226, y+25, round(132*row["win_rate"]), 10), LIME, 4)
                self.text(f"{row['win_rate']:.0%}", 370, y+20, 16, LIME, True)
                for x, metric in [(463, "opened"), (588, "moves"), (725, "ms")]:
                    self.text(f"{row[metric]:.1f}", x, y+20, 16, TEXT, mono=True)
                games = [r for r in self.results["runs"] if r["solver"] == name]
                cols = 25 if count == 50 else count
                step = min(25, 250//cols)
                for j, result in enumerate(games):
                    rect = (839+j%cols*step, y+(10+j//cols*21 if count == 50 else 18), step-2, 18 if count == 50 else 24)
                    seed = result["metrics"]["seed"]
                    hover = self.target(rect, partial(self.new_replay, mine_game(name), seed, name, True))
                    self.box(rect, TEXT if hover else LIME if result["outcome"] == "WIN" else CORAL, 3)
                    if hover:
                        self.text(f"Seed {seed}   /   {SHORT[name]}   /   {result['outcome']}", 38, 718, 15, LILAC, True)

    def replays(self):
        paths = sorted(REPLAYS.glob("*.json"), reverse=True)
        self.text("Saved replays", 36, 104, 30, TEXT, True)
        self.text("Rebuild a seeded round and check every step before playback.", 37, 151, 16, MUTED)
        if not paths:
            self.box((36, 210, 1068, 406))
            self.text("No saved rounds yet", 570, 310, 27, TEXT, True, center=True)
            self.text("Preview a seeded round or pick a result in the solver lab, then choose Save replay.", 570, 361, 17, MUTED, center=True)
            self.button((461, 412, 218, 46), "Browse games", partial(self.navigate, 0), LIME)
            return
        self.replay_page = min(self.replay_page, (len(paths)-1)//7)
        start = self.replay_page*7
        for i, path in enumerate(paths[start:start+7]):
            y = 193 + i*67
            self.box((36, y, 1068, 58))
            parts = path.stem.split("-", 2)
            title = path.stem
            if len(parts) == 3 and parts[0].isdigit():
                title = f"{SHORT.get(parts[1], parts[1].title())}    /    Seed {parts[2]}"
            self.text(title, 56, y+18, 16, TEXT, mono=True, limit=640)
            self.text(time.strftime("%d %b %Y    %H:%M", time.localtime(path.stat().st_mtime)), 740, y+18, 15, MUTED)
            self.button((948, y+10, 135, 38), "Watch", partial(self.open_replay, path), LILAC)
        self.text(f"{start+1} - {min(start+7,len(paths))} of {len(paths)}", 38, 689, 15, MUTED)
        if start:
            self.button((850, 680, 118, 38), "Previous", partial(self.change_page, -1))
        if len(paths) > start+7:
            self.button((982, 680, 120, 38), "Next", partial(self.change_page, 1))

    def draw(self, mouse):
        self.begin(mouse)
        if self.viewer:
            self.viewer.draw(self, self.back, self.save)
        else:
            self.header()
            (self.library, self.lab, self.replays)[self.tab]()
        if self.notice and pg.time.get_ticks() < self.until:
            self.box((160, 707, 820, 39), LINE, 8)
            self.text(self.notice, 570, 726, 15, TEXT, center=True, limit=800)

    def event(self, ev):
        if ev.type == pg.QUIT:
            self.running = False
        elif ev.type == pg.MOUSEBUTTONDOWN and ev.button == 1:
            self.editing = False
            self.mouse = ev.pos
            self.click(ev.pos)
        elif ev.type == pg.MOUSEWHEEL and not self.viewer:
            self.change_page(-ev.y)
        elif ev.type == pg.KEYDOWN:
            if ev.key == pg.K_ESCAPE:
                self.back()
            elif self.viewer:
                self.viewer.key(ev.key)
            elif self.editing:
                if ev.key == pg.K_BACKSPACE:
                    self.seed = "" if self.replace_seed else self.seed[:-1]
                    self.replace_seed = False
                elif ev.key == pg.K_RETURN:
                    self.editing = False
                elif ev.unicode and ev.unicode in "0123456789" and (self.replace_seed or len(self.seed) < 10):
                    if self.replace_seed:
                        self.seed = ""
                        self.replace_seed = False
                    self.seed += ev.unicode
            elif ev.key in (pg.K_1, pg.K_2, pg.K_3):
                self.navigate(ev.key-pg.K_1)
            elif self.tab == 0:
                delta = {pg.K_LEFT: -1, pg.K_RIGHT: 1, pg.K_UP: -3, pg.K_DOWN: 3}
                if ev.key in delta:
                    self.index = (self.index + delta[ev.key]) % len(self.games)
                elif ev.key == pg.K_RETURN:
                    self.launch()
            elif self.tab == 1 and ev.key == pg.K_RETURN:
                self.benchmark()

    def run(self):
        clock = pg.time.Clock()
        while self.running:
            self.update()
            self.draw(pg.mouse.get_pos())
            pg.display.flip()
            for ev in pg.event.get():
                try:
                    self.event(ev)
                except (OSError, ValueError, RuntimeError) as exc:
                    self.report(str(exc))
            clock.tick(30)
