from os import environ
environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'  # Hide pygame support prompt
import pygame
from flask import Flask, jsonify, request, send_file
import threading
import io

from game_2048.constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, GAME_SIZE, BACKGROUND, EMPTY_CELL,
    TILE_COLORS, TEXT_DARK, TEXT_LIGHT,
)
from game_2048.session import ServerGame as Game

app = Flask(__name__)


# API Endpoints
game_instance = Game()

@app.route('/start', methods=['POST'])
def start_game():
    global game_instance
    game_instance = Game()
    return jsonify(game_instance.get_state_dict(include_max=False)), 201

@app.route('/move', methods=['POST'])
def make_move():
    game_id = request.args.get("game_id")
    if game_id is not None and game_id != game_instance.game_id:
        return jsonify({"error": "Unknown game_id"}), 404

    direction = request.json.get("direction")
    if direction not in ["UP", "DOWN", "LEFT", "RIGHT"]:
        return jsonify({"error": "Invalid move direction"}), 400

    moved = game_instance.move(direction)
    return jsonify(**game_instance.get_state_dict(include_max=False), moved=moved)

@app.route('/state', methods=['GET'])
def get_state():
    game_id = request.args.get("game_id")
    if game_id is not None and game_id != game_instance.game_id:
        return jsonify({"error": "Unknown game_id"}), 404

    return jsonify(game_instance.get_state_dict(include_max=False))

@app.route('/screenshot', methods=['GET'])
def screenshot():
    """Capture the game screen and return it as a PNG image."""
    if not pygame.display.get_surface():
        return jsonify({"error": "Game window not initialized"}), 500

    # Capture the screen to a byte stream
    screenshot_image = pygame.display.get_surface()
    img_bytes = io.BytesIO()
    pygame.image.save(screenshot_image, img_bytes, "PNG")  # Explicitly save as PNG
    img_bytes.seek(0)  # Reset stream pointer to the start

    return send_file(img_bytes, mimetype='image/png')

# Run Flask in a separate thread
def run_flask():
    app.run(debug=True, use_reloader=False)

# Pygame display functions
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

def reset_screen(window, game_id):
    """Display a reset screen with the new game ID centered."""
    window.fill(BACKGROUND)
    draw_text(window, f"Game ID: {game_id}", 36, WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2, TEXT_DARK)
    pygame.display.update()

def main():
    pygame.init()
    window = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption('2048 Extended')
    clock = pygame.time.Clock()

    # Closing the game window should also release the local API port.
    threading.Thread(target=run_flask, daemon=True).start()

    # Display initial game reset screen
    reset_screen(window, game_instance.game_id)
    # Non-blocking wait so the window stays responsive
    _reset_deadline = pygame.time.get_ticks() + 1000
    while pygame.time.get_ticks() < _reset_deadline:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
        clock.tick(30)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            elif event.type == pygame.KEYDOWN and not game_instance.game_over:
                moved = False
                if event.key == pygame.K_UP:
                    moved = game_instance.move('UP')
                elif event.key == pygame.K_DOWN:
                    moved = game_instance.move('DOWN')
                elif event.key == pygame.K_LEFT:
                    moved = game_instance.move('LEFT')
                elif event.key == pygame.K_RIGHT:
                    moved = game_instance.move('RIGHT')
                
                if moved:
                    pygame.display.set_caption(f'2048 - Max Tile: {game_instance.max_tile}')

        # Draw background
        window.fill(BACKGROUND)
        pygame.draw.rect(window, EMPTY_CELL, (10, 10, WINDOW_WIDTH - 20, 60), border_radius=5)

        # Display score and total moves at the top
        draw_text(window, f"Score: {game_instance.score} | Moves: {game_instance.total_moves} | Max: {game_instance.max_tile}", 24, WINDOW_WIDTH // 2, 40, TEXT_DARK)

        # Draw grid
        for i in range(GAME_SIZE):
            for j in range(GAME_SIZE):
                x = j * (WINDOW_WIDTH // GAME_SIZE)
                y = i * (WINDOW_WIDTH // GAME_SIZE) + 100
                value = game_instance.grid[i][j]
                pygame.draw.rect(window, TILE_COLORS.get(value, EMPTY_CELL), (x + 5, y + 5, WINDOW_WIDTH // GAME_SIZE - 10, WINDOW_WIDTH // GAME_SIZE - 10), border_radius=5)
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
                    draw_text(window, value, font_size, x + WINDOW_WIDTH // GAME_SIZE // 2, y + WINDOW_WIDTH // GAME_SIZE // 2, text_color)

        if game_instance.game_over:
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            overlay.fill((0, 0, 0))
            overlay.set_alpha(128)
            window.blit(overlay, (0, 0))
            draw_text(window, f"Game Over! Max: {game_instance.max_tile}", 64, WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2, TEXT_LIGHT)
        elif game_instance.game_won:
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            overlay.fill((255, 223, 0))
            overlay.set_alpha(128)
            window.blit(overlay, (0, 0))
            draw_text(window, "65536 Achieved!", 64, WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2, TEXT_DARK)

        pygame.display.update()
        clock.tick(60)

if __name__ == "__main__":
    main()
