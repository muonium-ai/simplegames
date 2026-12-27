from os import environ
environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'  # Hide pygame support prompt
import os
import sys
import time
import pygame
from pathlib import Path

if __package__:
    from .mine_engine import ProbabilityBoard, CellState
    from .board_controls import BoardControls, CELL_SIZE, HEADER_HEIGHT, Button, InputBox
else:
    sys.path.append(str(Path(__file__).resolve().parents[1]))
    from mine_engine import ProbabilityBoard, CellState
    from board_controls import BoardControls, CELL_SIZE, HEADER_HEIGHT, Button, InputBox
import game_support as support

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# Constants
GRID_WIDTH = 30
GRID_HEIGHT = 16
MINE_COUNT = 99
WINDOW_WIDTH = GRID_WIDTH * CELL_SIZE
WINDOW_HEIGHT = GRID_HEIGHT * CELL_SIZE + 100  # Extra height for two-line header
PADDING = 10  # Padding for spacing between buttons and elements

# Colors
GRAY = (192, 192, 192)
DARK_GRAY = (128, 128, 128)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
DARK_GREEN = (0, 128, 0)
DARK_RED = (128, 0, 0)
DARK_BLUE = (0, 0, 128)
BROWN = (128, 128, 0)
BLACK = (0, 0, 0)

# Number colors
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

class Minesweeper(BoardControls, ProbabilityBoard):
    # Add image paths as class constants
    FLAG_IMAGE_PATH = os.path.join(SCRIPT_DIR, "images/red-flag.png")
    MINE_IMAGE_PATH = os.path.join(SCRIPT_DIR, "images/landmine.png")

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Minesweeper")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 20)
        
        # Initialize game state # crash fixing
        self.total_moves = 0
        # SOLVER mode: when True, draw a "SOLVER" badge in the HUD and bump FPS.
        self.autoplay = False
        self.window_size = (WINDOW_WIDTH, WINDOW_HEIGHT)
        self.window = pygame.display.set_mode(self.window_size)
        
        # Button layout with dynamic widths
        button_height = 30
        button_y = 10
        current_x = PADDING

        # Create buttons with dynamic positioning
        self.new_game_button = Button(current_x, button_y, "New Game")
        current_x += self.new_game_button.width + PADDING
        
        self.restart_button = Button(current_x, button_y, "Restart Game")
        current_x += self.restart_button.width + PADDING
        
        self.quick_start_button = Button(current_x, button_y, "Quick Start")
        current_x += self.quick_start_button.width + PADDING
        
        self.hint_button = Button(current_x, button_y, "Hint")
        current_x += self.hint_button.width + PADDING
        
        self.solve_button = Button(current_x, button_y, "Solve It")
        current_x += self.solve_button.width + PADDING

        self.pause_button = Button(current_x, button_y, "Pause")

        # Game-Lost modal buttons (manual mode only; autoplay auto-restarts
        # via the T-000117 path). Positioned at fixed window-center coords
        # so click hit-testing works the same frame the modal first draws.
        modal_button_y = WINDOW_HEIGHT // 2 + 30
        self.lost_new_game_button = Button(
            WINDOW_WIDTH // 2 - 210, modal_button_y, "Play New Game", height=40,
        )
        self.lost_exit_button = Button(
            WINDOW_WIDTH // 2 + 30, modal_button_y, "Exit Game", height=40,
        )

        # Pause state
        self.is_paused = False
        self.pause_start_time = 0
        self.total_pause_time = 0

        # Input box for seed and display for time, points, hints
        self.seed_input_box = InputBox(PADDING, HEADER_HEIGHT - 35, 100, 30)
        self.seed = None
        self.hints_used = 0
        self.reset_game()

        # Load and scale images
        try:
            self.flag_img = pygame.image.load(self.FLAG_IMAGE_PATH).convert_alpha()
            self.mine_img = pygame.image.load(self.MINE_IMAGE_PATH).convert_alpha()
            
            # Calculate image size (80% of cell size)
            self.img_size = int(CELL_SIZE * 0.8)
            
            # Scale images
            self.flag_img = pygame.transform.scale(self.flag_img, 
                                                 (self.img_size, self.img_size))
            self.mine_img = pygame.transform.scale(self.mine_img, 
                                                 (self.img_size, self.img_size))
            
            self.images_loaded = True
        except (pygame.error, FileNotFoundError) as e:
            print(f"Error loading images: {e}")
            self.images_loaded = False

    def reset_game(self, seed=None):
        self.reset_board(GRID_WIDTH, GRID_HEIGHT, MINE_COUNT, seed)
        self.start_time = pygame.time.get_ticks()
        self.level_start_time = time.monotonic()
        self.elapsed_time = self.total_pause_time = 0
        self.is_paused = False
        self.pause_button.update_text("Pause")
        self.pause_button.set_paused(False)
        self.seed_input_box.text = str(self.seed)
        self.seed_input_box.txt_surface = self.font.render(str(self.seed), True, WHITE)
        self.update_probabilities()

    def handle_victory(self):
        """Handle victory state and display"""
        self.victory = True
        self.game_over = True
        self.show_victory_screen()

    def show_victory_screen(self):
        """Display victory screen with statistics"""
        # Create semi-transparent overlay
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.fill((255, 255, 255))
        overlay.set_alpha(128)
        self.screen.blit(overlay, (0, 0))
        
        # Display victory message and stats
        victory_font = pygame.font.Font(None, 64)
        stats_font = pygame.font.Font(None, 36)
        
        # Victory text
        victory_text = victory_font.render("Victory!", True, DARK_GREEN)
        text_rect = victory_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 50))
        self.screen.blit(victory_text, text_rect)
        
        # Statistics
        stats = [
            f"Time: {self.elapsed_time}s",
            f"Points: {self.points}",
            f"Hints Used: {self.hints_used}",
            f"Total Moves: {self.total_moves}"
        ]
        
        for i, stat in enumerate(stats):
            stat_text = stats_font.render(stat, True, BLACK)
            text_rect = stat_text.get_rect(
                center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 30 * i)
            )
            self.screen.blit(stat_text, text_rect)

    def draw(self):
        self.screen.fill(GRAY)
        pygame.draw.rect(self.screen, DARK_GRAY, (0, 0, WINDOW_WIDTH, HEADER_HEIGHT))
        
        # Draw buttons on the first line
        self.new_game_button.draw(self.screen, self.font)
        self.restart_button.draw(self.screen, self.font)
        self.quick_start_button.draw(self.screen, self.font)
        self.hint_button.draw(self.screen, self.font)
        self.solve_button.draw(self.screen, self.font)
        self.pause_button.draw(self.screen, self.font)

        # Draw second line of header with seed, time, points, hints
        self.seed_input_box.draw(self.screen)

        timer_label = f"Time: {self.elapsed_time}" + ("  [SOLVER]" if self.autoplay else "")
        timer_text = self.font.render(timer_label, True, RED)
        self.screen.blit(timer_text, (120 + PADDING, HEADER_HEIGHT - 35))
        
        points_text = self.font.render(f"Points: {self.points}", True, RED)
        self.screen.blit(points_text, (250 + 2 * PADDING, HEADER_HEIGHT - 35))

        hints_text = self.font.render(f"Hints Used: {self.hints_used}", True, RED)
        self.screen.blit(hints_text, (400 + 3 * PADDING, HEADER_HEIGHT - 35))
        
        mines_text = self.font.render(f"Mines: {self.mines_remaining} | Hidden: {self.count_hidden()} ", True, RED)
        self.screen.blit(mines_text, (600 + 4 * PADDING, HEADER_HEIGHT - 35))

        # ESC to quit hint
        esc_hint = self.small_font.render("ESC to quit", True, WHITE)
        self.screen.blit(esc_hint, (WINDOW_WIDTH - esc_hint.get_width() - PADDING, HEADER_HEIGHT - 18))

        # Draw grid
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                self.draw_cell(x, y)

        if self.game_over:
            if self.victory:
                self.draw_message("Victory!")
            elif self.autoplay:
                # Autoplay losses use the existing simple overlay so the
                # T-000117 auto-restart loop isn't blocked by clickable UI.
                self.draw_message("Game Over!")
            else:
                self.draw_game_lost_modal()

        # Add victory message if game won through auto-marking
        if self.victory:
            font = pygame.font.Font(None, 48)
            text = font.render("Victory!", True, (0, 255, 0))
            text_rect = text.get_rect(center=(self.window_size[0]//2, self.window_size[1]//2))
            self.window.blit(text, text_rect)

    def draw_message(self, message):
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.fill((0, 0, 0))
        overlay.set_alpha(128)
        self.screen.blit(overlay, (0, 0))
        text = self.font.render(message, True, WHITE)
        text_rect = text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
        self.screen.blit(text, text_rect)
        restart_text = self.font.render("Press R to restart", True, WHITE)
        restart_rect = restart_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 50))
        self.screen.blit(restart_text, restart_rect)

    def draw_game_lost_modal(self):
        """Manual-mode loss screen: title + Play New Game / Exit Game buttons."""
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
        self.lost_new_game_button.draw(self.screen, self.font)
        self.lost_exit_button.draw(self.screen, self.font)

    def run(self):
        running = True
        self.left_click_held = False
        self.right_click_held = False

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                    pygame.quit()
                    sys.exit(0)
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        self.left_click_held = True
                    elif event.button == 3:
                        self.right_click_held = True

                    if self.left_click_held and self.right_click_held:
                        self.handle_both_clicks(event.pos)

                    elif event.button == 1:
                        # When the Game-Lost modal is up (manual loss), only
                        # its two buttons accept clicks — header + grid are
                        # disabled until the player decides.
                        if (self.game_over and not self.victory
                                and not self.autoplay):
                            if self.lost_new_game_button.handle_event(event):
                                self.reset_game()
                            elif self.lost_exit_button.handle_event(event):
                                pygame.quit()
                                sys.exit(0)
                            continue
                        if self.new_game_button.handle_event(event):
                            self.reset_game()
                        elif self.restart_button.handle_event(event):
                            self.reset_game(self.seed)
                        elif self.quick_start_button.handle_event(event):
                            self.quick_start()
                        elif self.hint_button.handle_event(event):
                            self.hint()
                        elif self.solve_button.handle_event(event):
                            self.solve_it()
                        elif self.pause_button.handle_event(event):
                            self.toggle_pause()
                        elif event.pos[1] > HEADER_HEIGHT:  # Only process clicks on grid below header
                            self.handle_click(event.pos, event.button == 3)
                    elif event.button == 3:
                        self.handle_click(event.pos, right_click=True)

                elif event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 1:
                        self.left_click_held = False
                    elif event.button == 3:
                        self.right_click_held = False

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.reset_game()
                    elif event.key == pygame.K_q:
                        self.reset_game()
                        self.quick_start()
                        print("New game started and quick start invoked via 'Q' key.")
                    elif event.key == pygame.K_h:
                        self.hint()
                        print("Hint invoked via 'H' key.")
                    elif event.key == pygame.K_m:
                        print("Mark-probable-mines (M key): not implemented")
                    else:
                        seed_input = self.seed_input_box.handle_event(event)
                        if seed_input is not None:
                            self.reset_game(seed_input)

            # In --autoplay, play one solver step every ~80ms so the board
            # fills in visibly instead of being painted in a single tick.
            if self.autoplay and not self.game_over:
                now = pygame.time.get_ticks()
                last = getattr(self, "_last_autoplay_tick", 0)
                if now - last >= 80:
                    self.autoplay_step()
                    self._last_autoplay_tick = now

            # Update timer only if the game is active
            if not self.game_over:
                self.elapsed_time = self.get_game_time()
            self.draw()
            pygame.display.flip()
            # Double the FPS cap while in autoplay/solver mode (uniform autoplay UX).
            self.clock.tick(120 if self.autoplay else 60)

            # T-000117: in autoplay/solver mode, when game ends print outcome,
            # hold ~1s, and start a new round.
            if self.autoplay and self.game_over:
                outcome = "WIN" if (self.victory or self._all_safe_revealed()) else "LOSS"
                elapsed = time.monotonic() - getattr(self, "_round_start_time", time.monotonic())
                support.RoundStats("minesweeper-probability", outcome, elapsed, self.metrics()).report()
                restart_deadline = pygame.time.get_ticks() + 1000
                while pygame.time.get_ticks() < restart_deadline:
                    for event in pygame.event.get():
                        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                            pygame.quit()
                            sys.exit(0)
                    self.clock.tick(60)
                self.reset_game()
                self._round_start_time = time.monotonic()
                # autoplay_step() at the top of the next iteration will make
                # the first move on the freshly-reset board.

        pygame.quit()

    def draw_cell(self, x, y):
        cell = self.grid[y][x]
        rect = pygame.Rect(x * CELL_SIZE, 
                          y * CELL_SIZE + HEADER_HEIGHT, 
                          CELL_SIZE, CELL_SIZE)
        
        # Color mapping for numbers
        number_colors = {
            1: BLUE,
            2: DARK_GREEN,
            3: RED,
            4: DARK_BLUE,
            5: DARK_RED,
            6: (0, 128, 128),  # Teal
            7: BLACK,
            8: DARK_GRAY
        }

        # Draw base cell
        if cell.state == CellState.HIDDEN:
            # Hidden cell
            pygame.draw.rect(self.screen, GRAY, rect)
            pygame.draw.rect(self.screen, DARK_GRAY, rect, 1)
            
            # Show probability if game is active
            if not self.game_over:
                prob_text = f"{cell.probability:.2f}"
                prob_surface = self.small_font.render(prob_text, True, BLACK)
                text_rect = prob_surface.get_rect(center=rect.center)
                self.screen.blit(prob_surface, text_rect)

        elif cell.state == CellState.REVEALED:
            # Revealed cell
            pygame.draw.rect(self.screen, WHITE, rect)
            pygame.draw.rect(self.screen, DARK_GRAY, rect, 1)
            
            # Show number if has adjacent mines
            if cell.neighbor_mines > 0:
                color = number_colors.get(cell.neighbor_mines, BLACK)
                number_text = str(cell.neighbor_mines)
                text_surface = self.font.render(number_text, True, color)
                text_rect = text_surface.get_rect(center=rect.center)
                self.screen.blit(text_surface, text_rect)

        elif cell.state == CellState.FLAGGED:
            # Flagged cell
            pygame.draw.rect(self.screen, GRAY, rect)
            pygame.draw.rect(self.screen, DARK_GRAY, rect, 1)
            
            # Draw flag
            flag_points = [
                (rect.centerx - 8, rect.centery + 8),
                (rect.centerx - 8, rect.centery - 8),
                (rect.centerx + 4, rect.centery - 4),
                (rect.centerx - 8, rect.centery)
            ]
            pygame.draw.line(self.screen, BLACK, 
                            (rect.centerx - 8, rect.centery + 8),
                            (rect.centerx - 8, rect.centery - 8), 2)
            pygame.draw.polygon(self.screen, RED, flag_points)

        # Show mines on game over
        if self.game_over and cell.is_mine:
            if cell.was_clicked:
                pygame.draw.rect(self.screen, RED, rect)
            pygame.draw.circle(self.screen, BLACK, rect.center, CELL_SIZE // 4)

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Minesweeper with probability hints")
    parser.add_argument(
        "--autoplay",
        action="store_true",
        default=False,
        help="Auto-invoke the solver at startup (shows a SOLVER badge in the HUD).",
    )
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()

    game = Minesweeper()
    if args.autoplay:
        game.autoplay = True
        game._round_start_time = time.monotonic()
    if args.seed is not None:
        game.reset_game(args.seed)
    game.run()
