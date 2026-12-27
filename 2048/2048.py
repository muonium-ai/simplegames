from os import environ
environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'  # Hide pygame support prompt
import argparse
import os
import sys
import time
import pygame
from pathlib import Path

# Keep direct "python <folder>/<script>.py" launches working.
if not __package__:
    sys.path.append(str(Path(__file__).resolve().parents[1]))
import game_support as support

from game_2048.game import Game2048, MILESTONES as ALL_MILESTONES
from game_2048.constants import (
    GAME_SIZE, BACKGROUND, EMPTY_CELL, TILE_COLORS, TEXT_DARK, TEXT_LIGHT,
)

# Window size
WINDOW_WIDTH = 400
WINDOW_HEIGHT = 560

# Persistence
SAVE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'saved_progress.json')

# Milestone announcement duration (ms) - non-blocking overlay
MILESTONE_ANNOUNCE_MS = 1000


def load_saved_progress():
    try:
        return int(support.read_progress(SAVE_PATH).get("highest_milestone", 0))
    except (TypeError, ValueError, OverflowError):
        return 0


def save_progress(highest_milestone):
    support.save_progress(SAVE_PATH, highest_milestone=int(highest_milestone))


class Game(Game2048):
    """Attach the desktop HUD and personal best to the shared board."""
    def __init__(self):
        self.current_level = 0
        self.milestone_announce = None
        self.personal_best = load_saved_progress()
        self.start_time = time.monotonic()
        super().__init__()

    def update_highest_tile(self):
        super().update_highest_tile()
        for milestone, reached in self.milestones.items():
            if reached and milestone > self.current_level:
                self.current_level = milestone
                elapsed = time.monotonic() - self.start_time
                print(f"[2048] Milestone {milestone} reached in {elapsed:.2f}s", flush=True)
                self.milestone_announce = (milestone, pygame.time.get_ticks() + MILESTONE_ANNOUNCE_MS)
                if milestone > self.personal_best:
                    self.personal_best = milestone
                    save_progress(milestone)


def draw_text(window, text, font_size, x, y, color):
    # Adjust font size based on number of digits
    if len(str(text)) > 4:
        font_size = int(font_size * 0.8)
    if len(str(text)) > 5:
        font_size = int(font_size * 0.7)

    font = pygame.font.SysFont('Arial', font_size, bold=True)
    text_surface = font.render(str(text), True, color)
    text_rect = text_surface.get_rect(center=(x, y))
    window.blit(text_surface, text_rect)


def draw_text_left(window, text, font_size, x, y, color):
    """Render text with its left edge anchored at (x, y) (vertical center)."""
    font = pygame.font.SysFont('Arial', font_size, bold=True)
    text_surface = font.render(str(text), True, color)
    rect = text_surface.get_rect(midleft=(x, y))
    window.blit(text_surface, rect)


def draw_levels_panel(window, game, top_y):
    """Render the 'Levels reached' panel: one row of milestone chips.

    Unlocked milestones get a filled colored chip with a check glyph; locked
    ones get a dim empty chip with a dash.
    """
    panel_w = WINDOW_WIDTH - 20
    panel_h = 70
    pygame.draw.rect(window, EMPTY_CELL, (10, top_y, panel_w, panel_h), border_radius=5)
    draw_text_left(window, "Levels reached:", 16, 18, top_y + 14, TEXT_DARK)

    milestones = ALL_MILESTONES
    n = len(milestones)
    chip_w = (panel_w - 20) // n
    chip_h = 32
    chip_y = top_y + 28
    for i, m in enumerate(milestones):
        cx = 10 + 10 + i * chip_w
        unlocked = game.milestones.get(m, False)
        color = TILE_COLORS.get(m, EMPTY_CELL) if unlocked else (170, 160, 150)
        pygame.draw.rect(window, color,
                         (cx, chip_y, chip_w - 4, chip_h), border_radius=4)
        glyph = "v" if unlocked else "-"
        text_color = TEXT_DARK if (unlocked and m <= 4) else TEXT_LIGHT
        # Tile label
        label_font = pygame.font.SysFont('Arial', 12, bold=True)
        label_surf = label_font.render(str(m), True, text_color)
        window.blit(label_surf,
                    label_surf.get_rect(center=(cx + (chip_w - 4) // 2,
                                                chip_y + chip_h // 2 - 6)))
        # Status glyph
        glyph_font = pygame.font.SysFont('Arial', 12, bold=True)
        glyph_surf = glyph_font.render(glyph, True, text_color)
        window.blit(glyph_surf,
                    glyph_surf.get_rect(center=(cx + (chip_w - 4) // 2,
                                                chip_y + chip_h // 2 + 8)))

def main():
    parser = argparse.ArgumentParser(description="2048 Extended")
    parser.add_argument(
        "--autoplay",
        action="store_true",
        default=False,
        help="Run a built-in heuristic that picks moves until game over, "
             "then loops forever (ESC quits).",
    )
    args = parser.parse_args()
    autoplay = args.autoplay

    pygame.init()
    window = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption('2048 Extended')
    clock = pygame.time.Clock()

    game = Game()
    game_won = False
    # T-000117: monotonic round start so we can print outcome timing.
    round_start_time = time.monotonic()
    # Throttle autoplay moves so the play remains watchable.
    AUTOPLAY_MOVE_INTERVAL_MS = 100
    next_autoplay_move_ms = pygame.time.get_ticks()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                pygame.quit()
                sys.exit(0)
            elif event.type == pygame.KEYDOWN and not game.is_game_over() and not autoplay:
                moved = False
                if event.key == pygame.K_UP:
                    moved = game.move('UP')
                elif event.key == pygame.K_DOWN:
                    moved = game.move('DOWN')
                elif event.key == pygame.K_LEFT:
                    moved = game.move('LEFT')
                elif event.key == pygame.K_RIGHT:
                    moved = game.move('RIGHT')

                if moved:
                    pygame.display.set_caption(f'2048 Extended - Max Tile: {game.max_tile}')

        # Autoplay: drive moves at a throttled cadence
        if autoplay and not game.is_game_over():
            now_ms = pygame.time.get_ticks()
            if now_ms >= next_autoplay_move_ms:
                direction = game.pick_move()
                if direction is not None:
                    game.move(direction)
                    pygame.display.set_caption(f'2048 Extended - Max Tile: {game.max_tile}')
                next_autoplay_move_ms = now_ms + AUTOPLAY_MOVE_INTERVAL_MS

        # Draw background
        window.fill(BACKGROUND)

        # Draw score and stats (two-line HUD: stats on top, level/personal best below)
        pygame.draw.rect(window, EMPTY_CELL, (10, 10, WINDOW_WIDTH - 20, 80), border_radius=5)
        draw_text(window, f"Score: {game.score} | Moves: {game.total_moves} | Max: {game.max_tile}",
                 22, WINDOW_WIDTH // 2, 30, TEXT_DARK)
        level_label = game.current_level if game.current_level else "-"
        best_label = game.personal_best if game.personal_best else "-"
        draw_text(window, f"Level: {level_label}  |  Personal best: {best_label}",
                 18, WINDOW_WIDTH // 2, 62, TEXT_DARK)

        # Draw grid with updated colors and font sizes
        for i in range(GAME_SIZE):
            for j in range(GAME_SIZE):
                x = j * (WINDOW_WIDTH // GAME_SIZE)
                y = i * (WINDOW_WIDTH // GAME_SIZE) + 110
                value = game.grid[i][j]
                
                pygame.draw.rect(window, 
                               TILE_COLORS.get(value, EMPTY_CELL),
                               (x + 5, y + 5, WINDOW_WIDTH // GAME_SIZE - 10, WINDOW_WIDTH // GAME_SIZE - 10),
                               border_radius=5)

                if value != 0:
                    # Dynamic font sizing based on number length
                    if value <= 4:
                        font_size = 48
                    elif value <= 512:
                        font_size = 36
                    elif value <= 16384:
                        font_size = 24
                    else:
                        font_size = 20
                    
                    text_color = TEXT_DARK if value <= 4 else TEXT_LIGHT
                    draw_text(window, value, font_size,
                            x + WINDOW_WIDTH // GAME_SIZE // 2,
                            y + WINDOW_WIDTH // GAME_SIZE // 2,
                            text_color)

        # Always visible ESC-to-quit hint (bottom-center)
        draw_text(window, "ESC to quit", 16,
                  WINDOW_WIDTH // 2, WINDOW_HEIGHT - 12, TEXT_DARK)

        # Non-blocking ~1s milestone announcement overlay (T-000056 pattern).
        if game.milestone_announce is not None:
            value, expires = game.milestone_announce
            if pygame.time.get_ticks() < expires:
                banner = pygame.Surface((WINDOW_WIDTH, 60))
                banner.fill((40, 40, 40))
                banner.set_alpha(200)
                window.blit(banner, (0, WINDOW_HEIGHT // 2 - 30))
                draw_text(window, f"Milestone Reached: {value}!",
                          28, WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2, TEXT_LIGHT)
            else:
                game.milestone_announce = None

        if game.is_game_over():
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            overlay.fill((0, 0, 0))
            overlay.set_alpha(160)
            window.blit(overlay, (0, 0))
            draw_text(window, f"Game Over! Max: {game.highest_tile}",
                     48, WINDOW_WIDTH // 2, 130, TEXT_LIGHT)
            draw_text(window, f"Level: {game.current_level if game.current_level else '-'}  |  Best: {game.personal_best if game.personal_best else '-'}",
                      20, WINDOW_WIDTH // 2, 175, TEXT_LIGHT)
            draw_levels_panel(window, game, WINDOW_HEIGHT - 160)
            draw_text(window, "ESC to quit", 20,
                      WINDOW_WIDTH // 2, WINDOW_HEIGHT - 80, TEXT_LIGHT)
        elif game.has_won():
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            overlay.fill((255, 223, 0))
            overlay.set_alpha(160)
            window.blit(overlay, (0, 0))
            draw_text(window, "65536 Achieved!",
                     48, WINDOW_WIDTH // 2, 130, TEXT_DARK)
            draw_text(window, f"Level: {game.current_level}  |  Best: {game.personal_best}",
                      20, WINDOW_WIDTH // 2, 175, TEXT_DARK)
            draw_levels_panel(window, game, WINDOW_HEIGHT - 160)

        pygame.display.update()
        clock.tick(60)

        # T-000117: in autoplay mode, on game end print outcome, hold ~1s, restart.
        if autoplay and (game.is_game_over() or game.has_won()):
            outcome = "WIN" if game.has_won() else "LOSS"
            elapsed = time.monotonic() - round_start_time
            support.RoundStats("2048", outcome, elapsed, game.metrics()).report()
            restart_deadline = pygame.time.get_ticks() + 1000
            while pygame.time.get_ticks() < restart_deadline:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT or (
                        event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
                    ):
                        pygame.quit()
                        sys.exit(0)
                clock.tick(60)
            game = Game()
            game_won = False
            round_start_time = time.monotonic()
            next_autoplay_move_ms = pygame.time.get_ticks()

if __name__ == "__main__":
    main()