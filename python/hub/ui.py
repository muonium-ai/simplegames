"""Shared drawing primitives for the library, score table and replay player."""
from functools import lru_cache
import pygame as pg

SIZE = (1140, 752)
BG, PANEL, RAISED, LINE = "#101320", "#1b2032", "#2a3149", "#39425c"
TEXT, MUTED, LIME, LILAC, CORAL = "#f6f6fb", "#adb7d1", "#c1f785", "#b5a3ff", "#ff987f"


@lru_cache(None)
def font(size, bold=False, mono=False):
    family = "Menlo,Consolas,DejaVu Sans Mono" if mono else "Arial,DejaVu Sans,Liberation Sans"
    return pg.font.SysFont(family, size, bold=bold)


class Canvas:
    def __init__(self, surface):
        self.screen = surface
        self.targets = []
        self.mouse = (-1, -1)

    def box(self, rect, color=PANEL, radius=12, width=0):
        pg.draw.rect(self.screen, color, rect, width, border_radius=radius)

    def text(self, value, x, y, size=16, color=TEXT, bold=False, *, center=False, mono=False, limit=None):
        face = font(size, bold, mono)
        s = str(value)
        if limit and face.size(s)[0] > limit:
            while s and face.size(s + "...")[0] > limit:
                s = s[:-1]
            s += "..."
        image = face.render(s, True, color)
        rect = image.get_rect(center=(x, y)) if center else image.get_rect(topleft=(x, y))
        self.screen.blit(image, rect)

    def paragraph(self, value, x, y, width, size=16):
        line = ""
        for word in value.split():
            candidate = f"{line} {word}".strip()
            if font(size).size(candidate)[0] > width:
                self.text(line, x, y, size, MUTED)
                line, y = word, y + size + 6
            else:
                line = candidate
        self.text(line, x, y, size, MUTED)

    def target(self, rect, action):
        rect = pg.Rect(rect)
        self.targets.append((rect, action))
        return rect.collidepoint(self.mouse)

    def button(self, rect, label, action, accent=None, size=15):
        rect = pg.Rect(rect)
        hover = self.target(rect, action)
        self.box(rect, (TEXT if hover else accent) if accent else (LINE if hover else RAISED), 9)
        self.text(label, *rect.center, size, BG if accent else TEXT, True, center=True)

    def click(self, pos):
        for rect, callback in reversed(self.targets):
            if rect.collidepoint(pos):
                callback()
                break

    def begin(self, mouse):
        self.screen.fill(BG)
        self.targets = []
        self.mouse = mouse
