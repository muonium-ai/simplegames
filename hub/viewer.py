"""Seekable player for a verified round. No engine state is edited during playback."""
import pygame as pg

from .ui import BG, RAISED, TEXT, MUTED, LIME, LILAC, CORAL

COLORS = {"U": "#f6f7fc", "L": "#ff974d", "R": "#fa6069", "F": "#52d7a1",
          "D": "#ffe16d", "B": "#599cf8"}


class Viewer:
    def __init__(self, data, frames, saved=False):
        self.data, self.frames = data, frames
        self.saved = saved
        self.index = 0
        self.playing = True
        self.speed = 1
        self.last = pg.time.get_ticks()
        self.period = 430 if data["game"] == "rubiks" or data["solver"] == "probability" else 95

    def seek(self, value):
        self.index = max(0, min(len(self.frames)-1, value))
        self.playing = False

    def toggle(self):
        if self.index == len(self.frames)-1:
            self.index = 0
        self.playing = not self.playing
        self.last = pg.time.get_ticks()

    def faster(self):
        self.speed = {1: 2, 2: 4, 4: 0.5, 0.5: 1}[self.speed]

    def key(self, key):
        if key in (pg.K_LEFT, pg.K_RIGHT):
            self.seek(self.index + (1 if key == pg.K_RIGHT else -1))
        elif key == pg.K_SPACE:
            self.toggle()
        elif key == pg.K_HOME:
            self.seek(0)
        elif key == pg.K_END:
            self.seek(len(self.frames)-1)

    def draw(self, ui, back, save):
        now = pg.time.get_ticks()
        end = len(self.frames)-1
        if self.playing and now - self.last >= self.period / self.speed:
            self.index = min(self.index+1, end)
            self.last = now
            if self.index == end:
                self.playing = False
        label, cells, info = self.frames[self.index]
        name = self.data["solver"] or self.data["game"]
        ui.button((36, 25, 96, 38), "<  Back", back)
        ui.text({"rubiks": "Cube Solver", "csp_solver": "CSP Solver"}.get(name, name.replace("_", " ").title()), 156, 27, 26, TEXT, True)
        ui.text(f"SEED  {self.data['metrics']['seed']}", 490, 36, 15, LILAC, mono=True, limit=360)
        if self.saved:
            ui.text("Saved replay", 985, 36, 16, LIME, True)
        else:
            ui.button((942, 25, 162, 39), "Save replay", save, LIME)
        ui.box((36, 85, 1068, 475))
        if self.data["game"] == "2048":
            for i, v in enumerate(cells):
                x, y = 365 + i % 4 * 105, 117 + i // 4 * 105
                color = (RAISED, "#dce4fb", "#c8baff", "#aa91ff", "#ffbea3", CORAL,
                         "#ff7779", "#f7df81", LIME, "#68e3ca")[min(9, v.bit_length()-1) if v else 0]
                ui.box((x, y, 96, 96), color, 10)
                if v:
                    ui.text(v, x+48, y+48, 34 if v < 1000 else 26, BG, True, center=True)
        elif self.data["game"] == "rubiks":
            for face, (col, row) in enumerate(((1, 0), (2, 1), (1, 1), (1, 2), (0, 1), (3, 1))):
                for j in range(9):
                    x, y = 266 + col*154 + j%3*48, 99 + row*154 + j//3*48
                    ui.box((x, y, 44, 44), COLORS[cells[face*9+j]], 6)
        else:
            for i, v in enumerate(cells):
                x, y = 150 + (i%30)*28, 100 + (i//30)*28
                ui.box((x,y,26,26), "#525f81" if v == "?" else RAISED, 4)
                if v not in "?0":
                    color = {"1": "#90c6ff", "2": LIME, "3": CORAL, "F": "#ffd371", "*": CORAL}
                    ui.text(v, x+13, y+13, 17, color.get(v, LILAC), True, center=True)
        outcome = self.data["outcome"] if self.index == end else label
        ui.text(f"Step {self.index} / {end}", 38, 578, 18, TEXT, True)
        ui.text(outcome, 570, 590, 18, CORAL if outcome == "LOSS" else LIME, True, center=True)
        ui.text(info, 914, 578, 17, MUTED)
        ui.box((40, 622, 1060, 7), RAISED, 4)
        width = round(1060*self.index/max(1, end))
        ui.box((40, 622, width, 7), LIME, 4)
        pg.draw.circle(ui.screen, LIME, (40+width, 625), 8)
        ui.target((34, 610, 1072, 30), lambda: self.seek(round((ui.mouse[0]-40)*end/1060)))
        ui.button((38, 663, 125, 46), "Previous", lambda: self.seek(self.index-1))
        ui.button((175, 663, 135, 46), "Pause" if self.playing else "Restart" if self.index == end else "Play", self.toggle, LIME)
        ui.button((322, 663, 110, 46), "Next", lambda: self.seek(self.index+1))
        ui.button((444, 663, 90, 46), f"{self.speed}x", self.faster)
        ui.text("Space   Play / pause       Arrows   Step       Esc   Back", 678, 678, 15, MUTED)
