from os import environ
environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'  # Hide pygame support prompt
import os
import sys
import time
import pygame
from pathlib import Path

if __package__:
    from .mine_engine import Board, CellState
    from .board_controls import BoardControls, CELL_SIZE, HEADER_HEIGHT, Button, InputBox, BUTTON_COLOR, BUTTON_HOVER_COLOR
else:
    sys.path.append(str(Path(__file__).resolve().parents[1]))
    from mine_engine import Board, CellState
    from board_controls import BoardControls, CELL_SIZE, HEADER_HEIGHT, Button, InputBox, BUTTON_COLOR, BUTTON_HOVER_COLOR
import game_support as support

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SAVED_PROGRESS_PATH = os.path.join(SCRIPT_DIR, "saved_progress.json")

# Constants
PADDING = 10  # Padding for spacing between buttons and elements

# T-000099: named difficulty levels (classic Windows Minesweeper sizing).
# Stored as ordered list so we can compare "highest beaten".
DIFFICULTIES = {
    "Beginner":     {"width":  9, "height":  9, "mines": 10},
    "Intermediate": {"width": 16, "height": 16, "mines": 40},
    "Expert":       {"width": 30, "height": 16, "mines": 99},
}
DIFFICULTY_ORDER = ["Beginner", "Intermediate", "Expert"]
DEFAULT_DIFFICULTY = "Beginner"

# Default dimensions exported for callers that build a Beginner board.
GRID_WIDTH = DIFFICULTIES[DEFAULT_DIFFICULTY]["width"]
GRID_HEIGHT = DIFFICULTIES[DEFAULT_DIFFICULTY]["height"]
MINE_COUNT = DIFFICULTIES[DEFAULT_DIFFICULTY]["mines"]

# Minimum window width so the header buttons + level-select buttons fit even on Beginner.
MIN_WINDOW_WIDTH = 960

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

def load_saved_progress():
    value = support.read_progress(SAVED_PROGRESS_PATH).get("highest_difficulty")
    return value if isinstance(value, str) and value in DIFFICULTIES else None


def save_progress(highest_difficulty):
    support.save_progress(SAVED_PROGRESS_PATH, highest_difficulty=highest_difficulty)


class Minesweeper(BoardControls, Board):
    # Add image paths as class constants
    FLAG_IMAGE_PATH = os.path.join(SCRIPT_DIR, "images/red-flag.png")
    MINE_IMAGE_PATH = os.path.join(SCRIPT_DIR, "images/landmine.png")

    def __init__(self, difficulty=DEFAULT_DIFFICULTY):
        pygame.init()
        # Difficulty must be applied before we size the window.
        self.difficulty = difficulty
        self._apply_difficulty(difficulty)
        self.highest_beaten = load_saved_progress()

        self.screen = pygame.display.set_mode((self.window_width, self.window_height))
        pygame.display.set_caption("Minesweeper")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)

        # Initialize game state # crash fixing
        self.total_moves = 0
        self.window_size = (self.window_width, self.window_height)
        self.window = self.screen
        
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

    def _apply_difficulty(self, name):
        """Size the desktop view for the selected difficulty."""
        cfg = DIFFICULTIES[name]
        self.window_width = max(cfg["width"] * CELL_SIZE, MIN_WINDOW_WIDTH)
        self.window_height = cfg["height"] * CELL_SIZE + 100
        self.difficulty = name

    def _resize_window(self):
        """Resize the pygame window to match the selected difficulty."""
        self.window_size = (self.window_width, self.window_height)
        self.screen = pygame.display.set_mode(self.window_size)
        self.window = self.screen

    def show_level_select(self):
        """T-000099: blocking level-select start screen. Returns chosen name."""
        # Use a comfortable fixed size for the menu screen.
        menu_w, menu_h = 640, 480
        self.window_size = (menu_w, menu_h)
        self.screen = pygame.display.set_mode(self.window_size)
        self.window = self.screen

        title_font = pygame.font.Font(None, 64)
        btn_font = pygame.font.Font(None, 48)
        sub_font = pygame.font.Font(None, 28)

        # Default highlight = highest beaten, else Beginner.
        default_name = self.highest_beaten or DEFAULT_DIFFICULTY

        button_w, button_h = 360, 60
        gap = 20
        start_y = 140
        buttons = []
        for i, name in enumerate(DIFFICULTY_ORDER):
            rect = pygame.Rect(
                (menu_w - button_w) // 2,
                start_y + i * (button_h + gap),
                button_w,
                button_h,
            )
            buttons.append((name, rect))

        clock = pygame.time.Clock()
        while True:
            mouse_pos = pygame.mouse.get_pos()
            for event in pygame.event.get():
                if event.type == pygame.QUIT or (
                    event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
                ):
                    pygame.quit()
                    sys.exit(0)
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for name, rect in buttons:
                        if rect.collidepoint(event.pos):
                            return name

            self.screen.fill(GRAY)
            title = title_font.render("Minesweeper", True, BLACK)
            self.screen.blit(title, title.get_rect(center=(menu_w // 2, 60)))
            sub = sub_font.render("Select difficulty (ESC to quit)", True, DARK_BLUE)
            self.screen.blit(sub, sub.get_rect(center=(menu_w // 2, 100)))

            for name, rect in buttons:
                hovered = rect.collidepoint(mouse_pos)
                is_default = (name == default_name)
                color = BUTTON_HOVER_COLOR if hovered else BUTTON_COLOR
                pygame.draw.rect(self.screen, color, rect, border_radius=6)
                if is_default:
                    pygame.draw.rect(self.screen, DARK_GREEN, rect, 4, border_radius=6)
                cfg = DIFFICULTIES[name]
                label = btn_font.render(name, True, WHITE)
                self.screen.blit(label, label.get_rect(center=rect.center))
                meta = sub_font.render(
                    f"{cfg['width']}x{cfg['height']}  -  {cfg['mines']} mines",
                    True, WHITE,
                )
                self.screen.blit(meta, (rect.right + 12, rect.centery - meta.get_height() // 2))

            if self.highest_beaten:
                hb = sub_font.render(
                    f"Highest beaten: {self.highest_beaten}", True, BLACK
                )
                self.screen.blit(hb, hb.get_rect(center=(menu_w // 2, menu_h - 30)))

            pygame.display.flip()
            clock.tick(60)

    def reset_game(self, seed=None):
        cfg = DIFFICULTIES[self.difficulty]
        self.reset_board(**cfg, seed=seed)
        self.start_time = pygame.time.get_ticks()
        self.level_start_time = time.monotonic()
        self.elapsed_time = self.total_pause_time = 0
        self.is_paused = False
        self.pause_button.update_text("Pause")
        self.pause_button.set_paused(False)
        self.seed_input_box.text = str(self.seed)
        self.seed_input_box.txt_surface = self.font.render(str(self.seed), True, WHITE)

    def handle_victory(self):
        """Handle victory state and display"""
        if self.victory:
            return
        self.victory = True
        self.game_over = True
        # T-000114: terminal print on win
        elapsed = time.monotonic() - getattr(self, "level_start_time", time.monotonic())
        print(f"[minesweeper] Difficulty {self.difficulty} cleared in {elapsed:.2f}s", flush=True)
        # T-000099: persist highest beaten difficulty.
        try:
            cur_idx = DIFFICULTY_ORDER.index(self.difficulty)
            prev_idx = (
                DIFFICULTY_ORDER.index(self.highest_beaten)
                if self.highest_beaten in DIFFICULTY_ORDER else -1
            )
            if cur_idx > prev_idx:
                self.highest_beaten = self.difficulty
                save_progress(self.difficulty)
        except ValueError:
            pass
        self.show_victory_screen()

    def show_victory_screen(self):
        """Display victory screen with statistics"""
        # Create semi-transparent overlay
        overlay = pygame.Surface((self.window_width, self.window_height))
        overlay.fill((255, 255, 255))
        overlay.set_alpha(128)
        self.screen.blit(overlay, (0, 0))
        
        # Display victory message and stats
        victory_font = pygame.font.Font(None, 64)
        stats_font = pygame.font.Font(None, 36)
        
        # Victory text
        victory_text = victory_font.render("Victory!", True, DARK_GREEN)
        text_rect = victory_text.get_rect(center=(self.window_width // 2, self.window_height // 2 - 50))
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
                center=(self.window_width // 2, self.window_height // 2 + 30 * i)
            )
            self.screen.blit(stat_text, text_rect)

    def draw(self):
        self.screen.fill(GRAY)
        pygame.draw.rect(self.screen, DARK_GRAY, (0, 0, self.window_width, HEADER_HEIGHT))
        
        # Draw buttons on the first line
        self.new_game_button.draw(self.screen, self.font)
        self.restart_button.draw(self.screen, self.font)
        self.quick_start_button.draw(self.screen, self.font)
        self.hint_button.draw(self.screen, self.font)
        self.solve_button.draw(self.screen, self.font)
        self.pause_button.draw(self.screen, self.font)

        # Draw second line of header with seed, time, points, hints
        self.seed_input_box.draw(self.screen)

        timer_text = self.font.render(f"Time: {self.elapsed_time}", True, RED)
        self.screen.blit(timer_text, (120 + PADDING, HEADER_HEIGHT - 35))
        
        points_text = self.font.render(f"Points: {self.points}", True, RED)
        self.screen.blit(points_text, (250 + 2 * PADDING, HEADER_HEIGHT - 35))

        hints_text = self.font.render(f"Hints Used: {self.hints_used}", True, RED)
        self.screen.blit(hints_text, (400 + 3 * PADDING, HEADER_HEIGHT - 35))
        
        mines_text = self.font.render(f"Mines: {self.mines_remaining} | Hidden: {self.count_hidden()} ", True, RED)
        self.screen.blit(mines_text, (600 + 4 * PADDING, HEADER_HEIGHT - 35))

        # T-000099: difficulty label in HUD (right side of second row).
        diff_text = self.font.render(f"Difficulty: {self.difficulty}", True, BLACK)
        diff_x = max(
            mines_text.get_width() + 600 + 5 * PADDING,
            self.window_width - diff_text.get_width() - PADDING,
        )
        self.screen.blit(diff_text, (diff_x, HEADER_HEIGHT - 35))

        # ESC to quit hint
        esc_font = pygame.font.Font(None, 20)
        esc_hint = esc_font.render("ESC to quit", True, WHITE)
        self.screen.blit(esc_hint, (self.window_width - esc_hint.get_width() - PADDING, HEADER_HEIGHT - 6))

        # Draw grid
        for y in range(self.GRID_HEIGHT):
            for x in range(self.GRID_WIDTH):
                cell = self.grid[y][x]
                rect = (x * CELL_SIZE, y * CELL_SIZE + HEADER_HEIGHT, CELL_SIZE, CELL_SIZE)
                if cell.state == CellState.HIDDEN:
                    pygame.draw.rect(self.screen, DARK_GRAY, rect)
                    pygame.draw.rect(self.screen, WHITE, rect, 1)
                elif cell.state == CellState.FLAGGED:
                    pygame.draw.rect(self.screen, DARK_GRAY, rect)
                    pygame.draw.rect(self.screen, WHITE, rect, 1)
                    if self.images_loaded:
                        # Center the flag image in the cell
                        img_x = rect[0] + (CELL_SIZE - self.img_size) // 2
                        img_y = rect[1] + (CELL_SIZE - self.img_size) // 2
                        self.screen.blit(self.flag_img, (img_x, img_y))
                    else:
                        flag_text = self.font.render("🚩", True, RED)
                        self.screen.blit(flag_text, (x * CELL_SIZE + 5, y * CELL_SIZE + HEADER_HEIGHT + 5))
                else:
                    pygame.draw.rect(self.screen, GRAY, rect)
                    pygame.draw.rect(self.screen, WHITE, rect, 1)
                    if cell.is_mine:
                        if self.images_loaded:
                            # Center the mine image in the cell
                            img_x = rect[0] + (CELL_SIZE - self.img_size) // 2
                            img_y = rect[1] + (CELL_SIZE - self.img_size) // 2
                            self.screen.blit(self.mine_img, (img_x, img_y))
                        else:
                            mine_text = self.font.render("💣", True, BLACK)
                            self.screen.blit(mine_text, (x * CELL_SIZE + 5, y * CELL_SIZE + HEADER_HEIGHT + 5))
                    elif cell.neighbor_mines > 0:
                        number_text = self.font.render(str(cell.neighbor_mines), True, NUMBER_COLORS[cell.neighbor_mines])
                        text_rect = number_text.get_rect(center=(x * CELL_SIZE + CELL_SIZE // 2, y * CELL_SIZE + CELL_SIZE // 2 + HEADER_HEIGHT))
                        self.screen.blit(number_text, text_rect)

        if self.game_over:
            if self.victory:
                self.draw_message("Victory!")
            else:
                self.draw_message("Game Over!")

        # Add victory message if game won through auto-marking
        if self.victory:
            font = pygame.font.Font(None, 48)
            text = font.render("Victory!", True, (0, 255, 0))
            text_rect = text.get_rect(center=(self.window_size[0]//2, self.window_size[1]//2))
            self.window.blit(text, text_rect)

    def draw_message(self, message):
        overlay = pygame.Surface((self.window_width, self.window_height))
        overlay.fill((0, 0, 0))
        overlay.set_alpha(128)
        self.screen.blit(overlay, (0, 0))
        text = self.font.render(message, True, WHITE)
        text_rect = text.get_rect(center=(self.window_width // 2, self.window_height // 2))
        self.screen.blit(text, text_rect)
        restart_text = self.font.render("Press R to restart  |  M for menu", True, WHITE)
        restart_rect = restart_text.get_rect(center=(self.window_width // 2, self.window_height // 2 + 50))
        self.screen.blit(restart_text, restart_rect)

    def run(self, seed=None):
        # T-000099: outer loop returns to level-select after each game.
        while True:
            chosen = self.show_level_select()
            self._apply_difficulty(chosen)
            self._resize_window()
            self.reset_game(seed)
            seed = None
            self._play_one_game()

    def _play_one_game(self):
        running = True
        self.left_click_held = False
        self.right_click_held = False
        victory_return_at = None  # pygame ticks at which to auto-return to menu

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
                        victory_return_at = None
                    elif event.key == pygame.K_m:
                        # T-000099: return to level-select on demand.
                        return
                    else:
                        seed_input = self.seed_input_box.handle_event(event)
                        if seed_input is not None:
                            self.reset_game(seed_input)
                            victory_return_at = None

            # Update timer only if the game is active
            if not self.game_over:
                self.elapsed_time = self.get_game_time()
            self.draw()
            pygame.display.flip()

            # T-000099: after a win, return to level-select after a brief pause
            # so the player can see the victory screen.
            if self.victory and victory_return_at is None:
                victory_return_at = pygame.time.get_ticks() + 2500
            if victory_return_at is not None and pygame.time.get_ticks() >= victory_return_at:
                return

            self.clock.tick(60)

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Minesweeper")
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()
    game = Minesweeper()
    game.run(args.seed)
