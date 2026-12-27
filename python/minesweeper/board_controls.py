"""Shared Pygame controls and mouse translation for the board views."""
import pygame

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BUTTON_COLOR = (70, 130, 180)
BUTTON_HOVER_COLOR = (100, 149, 237)
PAUSE_COLOR = (255, 255, 0)
CELL_SIZE = 32
HEADER_HEIGHT = 70


class Button:
    def __init__(self, x, y, text, height=30):
        self.text = text
        self.height = height
        self.is_hovered = False

        # Calculate width based on text
        font = pygame.font.Font(None, 36)
        text_surface = font.render(text, True, WHITE)
        self.width = max(text_surface.get_width() + 20, 110)  # Min width 110px

        self.rect = pygame.Rect(x, y, self.width, self.height)

    def handle_event(self, event):
        """Handle mouse events for the button"""
        mouse_pos = event.pos

        # Update hover state
        self.is_hovered = self.rect.collidepoint(mouse_pos)

        # Handle click
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.is_hovered:  # Left click
                return True
        return False

    def draw(self, screen, font):
        color = BUTTON_HOVER_COLOR if self.is_hovered else BUTTON_COLOR
        pygame.draw.rect(screen, color, self.rect)
        text_surface = font.render(self.text, True, WHITE)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)

    def update_text(self, text):
        self.text = text

    def set_paused(self, paused):
        self.paused = paused
        self.color = PAUSE_COLOR if paused else BUTTON_COLOR

class InputBox:
    def __init__(self, x, y, w, h, text=''):
        self.rect = pygame.Rect(x, y, w, h)
        self.color = BLACK
        self.text = text
        self.txt_surface = pygame.font.Font(None, 32).render(text, True, WHITE)
        self.active = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_RETURN:
                return self.text
            elif event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            else:
                self.text += event.unicode
            self.txt_surface = pygame.font.Font(None, 32).render(self.text, True, WHITE)
        return None

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.rect, 2)
        screen.blit(self.txt_surface, (self.rect.x + 5, self.rect.y + 5))


class BoardControls:
    def handle_click(self, pos, right_click=False):
        x, y = pos[0] // CELL_SIZE, (pos[1] - HEADER_HEIGHT) // CELL_SIZE
        self.play(x, y, "flag" if right_click else "reveal")

    def handle_both_clicks(self, pos):
        x = pos[0] // CELL_SIZE
        self.play(x, (pos[1] - HEADER_HEIGHT) // CELL_SIZE, "chord")

    def toggle_pause(self):
        current_time = pygame.time.get_ticks()
        if not self.is_paused:
            self.is_paused = True
            self.pause_start_time = current_time
            self.pause_button.update_text("Resume")
            self.pause_button.set_paused(True)
        else:
            self.is_paused = False
            self.total_pause_time += current_time - self.pause_start_time
            self.pause_button.update_text("Pause")
            self.pause_button.set_paused(False)

    def get_game_time(self):
        current_time = pygame.time.get_ticks()
        if self.is_paused:
            return (self.pause_start_time - self.start_time - self.total_pause_time) // 1000
        return (current_time - self.start_time - self.total_pause_time) // 1000
