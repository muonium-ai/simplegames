from os import environ
environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'  # Hide pygame support prompt
import pygame
import sys
import time
from pathlib import Path

if __package__:
    from .mine_engine import Board, CellState, SOLVERS
    from .board_controls import BoardControls, CELL_SIZE, HEADER_HEIGHT
else:
    sys.path.append(str(Path(__file__).resolve().parents[1]))
    from mine_engine import Board, CellState, SOLVERS
    from board_controls import BoardControls, CELL_SIZE, HEADER_HEIGHT
import game_support as support

# Constants
GRID_WIDTH = 30
GRID_HEIGHT = 16
MINE_COUNT = 99
WINDOW_WIDTH = GRID_WIDTH * CELL_SIZE
WINDOW_HEIGHT = GRID_HEIGHT * CELL_SIZE + 100  # Extra height for header

# Colors
GRAY = (192, 192, 192)
DARK_GRAY = (128, 128, 128)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
DARK_GREEN = (0, 128, 0)
DARK_BLUE = (0, 0, 128)
DARK_RED = (128, 0, 0)
BLACK = (0, 0, 0)

# Number colors for revealed cells
NUMBER_COLORS = {
    1: BLUE,
    2: DARK_GREEN,
    3: RED,
    4: DARK_BLUE,
    5: DARK_RED,
    6: (0, 128, 128),
    7: BLACK,
    8: GRAY
}

class Minesweeper(BoardControls, Board):
    def __init__(self, solver_name=None):
        pygame.init()  # Initialize Pygame
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Minesweeper")
        self.clock = pygame.time.Clock()

        # Initialize font after pygame.init()
        self.font = pygame.font.Font(None, 36)

        self.solver_name = solver_name
        self.is_solver_active = solver_name is not None

        # Game-Lost modal buttons (manual mode only; solver runs auto-restart
        # via the T-000117 path). Fixed-position rects so click hit-testing
        # works on the same frame the modal first draws.
        modal_button_y = WINDOW_HEIGHT // 2 + 30
        self.lost_new_game_rect = pygame.Rect(
            WINDOW_WIDTH // 2 - 210, modal_button_y, 200, 40,
        )
        self.lost_exit_rect = pygame.Rect(
            WINDOW_WIDTH // 2 + 30, modal_button_y, 160, 40,
        )

        self.reset_game()

    def reset_game(self, seed=None):
        self.reset_board(GRID_WIDTH, GRID_HEIGHT, MINE_COUNT, seed)
        self.step_count = 0
        self.solver = self.load_solver(self.solver_name) if self.is_solver_active else None

    def handle_click(self, pos, right_click=False):
        if not self.is_solver_active:
            super().handle_click(pos, right_click)

    def run(self):
        running = True
        # T-000117: record monotonic start of this round for outcome timing
        self._round_start_time = time.monotonic()
        while running:
            if self.is_solver_active and not self.game_over and not self.victory:
                self.step_count += 1
                move = self.solver.next_move()
                if move:
                    self.play(*move)

                    # Calculate hidden cells and mines remaining
                    hidden_cells = sum(1 for row in self.grid for cell in row if cell.state == CellState.HIDDEN)
                    mines_remaining = MINE_COUNT - sum(1 for row in self.grid for cell in row if cell.state == CellState.FLAGGED)

                    # Print step information
                    print(f"Step {self.step_count}: Hidden cells remaining: {hidden_cells}, Mines remaining: {mines_remaining}")

                else:
                    print("No moves available from the solver.")
                    self.game_over = True  # Stop if solver has no moves

            for event in pygame.event.get():
                if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                    pygame.quit()
                    sys.exit(0)
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    # When the Game-Lost modal is up (manual loss), only its
                    # two buttons accept clicks — grid clicks are ignored
                    # until the player chooses New Game or Exit.
                    if (event.button == 1
                            and self.game_over and not self.victory
                            and not self.is_solver_active):
                        if self.lost_new_game_rect.collidepoint(event.pos):
                            self.reset_game()
                            self._round_start_time = time.monotonic()
                            continue
                        if self.lost_exit_rect.collidepoint(event.pos):
                            pygame.quit()
                            sys.exit(0)
                        continue
                    self.handle_click(event.pos, event.button == 3)

            self.draw()
            pygame.display.flip()
            # Double the FPS cap when a solver is driving the game, matching the
            # uniform autoplay/solver speedup convention.
            self.clock.tick(120 if self.is_solver_active else 60)

            # T-000117: in solver/autoplay mode, on game end print outcome,
            # hold ~1s, then start a new round.
            if self.is_solver_active and (self.game_over or self.victory):
                outcome = "WIN" if self.victory else "LOSS"
                elapsed = time.monotonic() - self._round_start_time
                support.RoundStats("minesweeper-solver", outcome, elapsed, self.metrics()).report()
                restart_deadline = pygame.time.get_ticks() + 1000
                while pygame.time.get_ticks() < restart_deadline:
                    for event in pygame.event.get():
                        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                            pygame.quit()
                            sys.exit(0)
                    self.clock.tick(60)
                self.reset_game()
                self._round_start_time = time.monotonic()

        pygame.quit()

    def draw(self):
        self.screen.fill(GRAY)

        # ESC to quit hint
        esc_font = pygame.font.Font(None, 20)
        esc_hint = esc_font.render("ESC to quit", True, BLACK)
        self.screen.blit(esc_hint, (WINDOW_WIDTH - esc_hint.get_width() - 10, 5))

        # SOLVER badge with the active solver's name in the header.
        if self.is_solver_active:
            badge_font = pygame.font.Font(None, 28)
            badge = badge_font.render(f"SOLVER: {self.solver_name}", True, RED)
            self.screen.blit(badge, (10, 5))

        # HUD line: step counter (solver mode only), hidden cells remaining,
        # mines remaining (MINE_COUNT minus flag count). The print loop in
        # run() emits the same numbers — this just mirrors them on-screen.
        hud_font = pygame.font.Font(None, 24)
        hidden_left = sum(
            1 for row in self.grid for cell in row
            if cell.state == CellState.HIDDEN
        )
        flagged = sum(
            1 for row in self.grid for cell in row
            if cell.state == CellState.FLAGGED
        )
        mines_left = MINE_COUNT - flagged
        parts = []
        if self.is_solver_active:
            parts.append(f"Step: {self.step_count}")
        parts.append(f"Hidden: {hidden_left}")
        parts.append(f"Mines: {mines_left}")
        hud_text = hud_font.render("   ".join(parts), True, BLACK)
        self.screen.blit(hud_text, (10, 38))

        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                cell = self.grid[y][x]
                rect = (x * CELL_SIZE, y * CELL_SIZE + HEADER_HEIGHT, CELL_SIZE, CELL_SIZE)
                
                if cell.state == CellState.HIDDEN:
                    pygame.draw.rect(self.screen, DARK_GRAY, rect)
                    pygame.draw.rect(self.screen, WHITE, rect, 1)  # Add a border to hidden cells
                elif cell.state == CellState.REVEALED:
                    pygame.draw.rect(self.screen, GRAY, rect)
                    if cell.is_mine:
                        pygame.draw.circle(self.screen, BLACK, (x * CELL_SIZE + CELL_SIZE // 2, y * CELL_SIZE + HEADER_HEIGHT + CELL_SIZE // 2), CELL_SIZE // 4)
                    elif cell.neighbor_mines > 0:
                        number_text = self.font.render(str(cell.neighbor_mines), True, NUMBER_COLORS.get(cell.neighbor_mines, BLACK))
                        text_rect = number_text.get_rect(center=(x * CELL_SIZE + CELL_SIZE // 2, y * CELL_SIZE + HEADER_HEIGHT + CELL_SIZE // 2))
                        self.screen.blit(number_text, text_rect)
                elif cell.state == CellState.FLAGGED:
                    pygame.draw.rect(self.screen, DARK_GRAY, rect)
                    pygame.draw.circle(self.screen, RED, (x * CELL_SIZE + CELL_SIZE // 2, y * CELL_SIZE + HEADER_HEIGHT + CELL_SIZE // 2), CELL_SIZE // 4)

        # Manual-mode Game-Lost modal. Solver mode skips this because the
        # T-000117 auto-restart loop reshuffles the board within ~1s.
        if self.game_over and not self.victory and not self.is_solver_active:
            self.draw_game_lost_modal()

    def draw_game_lost_modal(self):
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.fill((0, 0, 0))
        overlay.set_alpha(180)
        self.screen.blit(overlay, (0, 0))
        title_font = pygame.font.Font(None, 72)
        title = title_font.render("Game Lost!", True, RED)
        self.screen.blit(
            title,
            title.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 80)),
        )
        subtitle = self.font.render("You clicked a mine.", True, WHITE)
        self.screen.blit(
            subtitle,
            subtitle.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 20)),
        )
        mouse_pos = pygame.mouse.get_pos()
        for rect, label in (
            (self.lost_new_game_rect, "Play New Game"),
            (self.lost_exit_rect, "Exit Game"),
        ):
            color = (100, 149, 237) if rect.collidepoint(mouse_pos) else (70, 130, 180)
            pygame.draw.rect(self.screen, color, rect)
            text = self.font.render(label, True, WHITE)
            self.screen.blit(text, text.get_rect(center=rect.center))

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Minesweeper with optional solver")
    parser.add_argument(
        "--solver",
        type=str,
        default=None,
        help="Name of the solver module to load from solvers/ (e.g. 'random_solver').",
    )
    # Accept a positional name for backward-compatibility with the previous
    # `python minesweeper_with_solver.py <solver_name>` invocation pattern.
    parser.add_argument(
        "solver_positional",
        nargs="?",
        default=None,
        help=argparse.SUPPRESS,
    )
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()

    solver_name = args.solver if args.solver is not None else args.solver_positional
    if solver_name is not None and solver_name not in SOLVERS:
        parser.error(f"Unknown solver. Choose from {SOLVERS}")
    game = Minesweeper(solver_name)
    if args.seed is not None:
        game.reset_game(args.seed)
    game.run()
