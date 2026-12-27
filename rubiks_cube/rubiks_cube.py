from os import environ
environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'  # Hide pygame support prompt

import argparse
import time
import pygame
import sys
from pygame.locals import KEYDOWN, K_ESCAPE, K_r, K_s, MOUSEBUTTONDOWN, QUIT
if __package__:
    from .cube_engine import Cube
else:
    from cube_engine import Cube

# Define colors for each face (using letters for cube state)
BLACK   = (  0,   0,   0)
WHITE   = (255, 255, 255)
RED     = (255,   0,   0)
GREEN   = (  0, 255,   0)
BLUE    = (  0,   0, 255)
ORANGE  = (255, 165,   0)
YELLOW  = (255, 255,   0)

# Map face letter to color for drawing
FACE_COLORS = {
    'U': WHITE,   # Up
    'D': YELLOW,  # Down
    'F': GREEN,   # Front
    'B': BLUE,    # Back
    'L': ORANGE,  # Left
    'R': RED      # Right
}

class RubiksCube(Cube):
    def draw(self, surface):
        # UI Module: Draw a simple flat 2D net of the cube
        sticker_size = 30
        gap = 5
        x_offset = 300
        y_offset = 50
        faces = self.faces
        # Draw Up face
        self.draw_face(surface, faces['U'], x_offset, y_offset, sticker_size, gap)
        # Draw Left, Front, Right, Back in a row
        faces_row = ['L','F','R','B']
        for i, face in enumerate(faces_row):
            self.draw_face(surface, faces[face], x_offset + i*(3*sticker_size + 3*gap + gap), y_offset + 3*sticker_size + 2*gap, sticker_size, gap)
        # Draw Down face
        self.draw_face(surface, faces['D'], x_offset, y_offset + 6*sticker_size + 4*gap, sticker_size, gap)
    
    def draw_face(self, surface, face_matrix, x, y, size, gap):
        for i, row in enumerate(face_matrix):
            for j, val in enumerate(row):
                rect = pygame.Rect(x + j*(size+gap), y + i*(size+gap), size, size)
                pygame.draw.rect(surface, FACE_COLORS.get(val, BLACK), rect)
                pygame.draw.rect(surface, BLACK, rect, 1)

def main():
    parser = argparse.ArgumentParser(description="Rubik's Cube Solver")
    parser.add_argument(
        "--autoplay",
        action="store_true",
        default=False,
        help="Scramble then solve automatically on launch, looping forever (ESC quits).",
    )
    args = parser.parse_args()

    pygame.init()
    screen = pygame.display.set_mode((800,600))
    pygame.display.set_caption("Rubik's Cube Solver")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 36)
    small_font = pygame.font.SysFont(None, 24)  # NEW: For move history

    cube = RubiksCube()
    solution = []

    # Create button rectangles for mouse control
    solve_button = pygame.Rect(20, 540, 150, 40)
    scramble_button = pygame.Rect(200, 540, 150, 40)

    solving = False
    solution_index = 0
    auto_solve = False
    status_message = "Ready"  # NEW: Status message for display
    next_move_time = 0  # Earliest tick (ms) at which the next auto-solve move may run
    autoplay = args.autoplay
    # Autoplay state: "idle" (need to scramble), "scrambling" (handled instantly),
    # "solving" (waiting for solve to finish), then loop back to idle.
    autoplay_state = "idle" if autoplay else None

    # T-000117: per-round monotonic start time for outcome timing print.
    round_start_time = time.monotonic()

    if autoplay:
        status_message = cube.scramble(20)
        solution = cube.solution()
        solving = True
        solution_index = 0
        auto_solve = True
        status_message = "Autoplay: Solving..."
        autoplay_state = "solving"
        round_start_time = time.monotonic()
    
    def draw_interface():
        screen.fill(WHITE)
        cube.draw(screen)
        
        # Draw buttons
        pygame.draw.rect(screen, BLACK, solve_button, 2)
        solve_text = font.render("Solve", True, BLACK)
        screen.blit(solve_text, solve_text.get_rect(center=solve_button.center))
        
        pygame.draw.rect(screen, BLACK, scramble_button, 2)
        scramble_text = font.render("Scramble", True, BLACK)
        screen.blit(scramble_text, scramble_text.get_rect(center=scramble_button.center))
        
        # Draw status and current move
        status = font.render(status_message, True, BLACK)
        screen.blit(status, (20, 20))
        
        if cube.current_move:
            if solving and auto_solve:
                move_text = font.render(f"Move: {cube.current_move} ({solution_index}/{len(solution)})", True, BLACK)
            else:
                move_text = font.render(f"Move: {cube.current_move}", True, BLACK)
            screen.blit(move_text, (20, 60))
        
        # ESC-to-quit hint
        esc_hint = small_font.render("ESC to quit", True, BLACK)
        screen.blit(esc_hint, (screen.get_width() - esc_hint.get_width() - 10, 10))

        # SOLVER badge when autoplay is active.
        if autoplay:
            badge = small_font.render("SOLVER", True, (200, 0, 0))
            screen.blit(badge, (screen.get_width() - badge.get_width() - 10, 32))

        # Draw move history with count
        history_y = 100
        history_text = small_font.render(f"Move History: (Total: {len(cube.move_history)})", True, BLACK)
        screen.blit(history_text, (20, history_y))
        
        # Show last 10 moves with numbers
        start_index = max(0, len(cube.move_history) - 10)
        for i, move in enumerate(cube.move_history[-10:]):
            move_num = start_index + i + 1
            move_text = small_font.render(f"#{move_num}: {move}", True, BLACK)
            screen.blit(move_text, (20, history_y + 20 + i*20))
        
        pygame.display.flip()
    
    while True:
        for event in pygame.event.get():
            if event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
                pygame.quit()
                sys.exit(0)
            elif event.type == MOUSEBUTTONDOWN:
                if solve_button.collidepoint(event.pos):
                    solution = cube.solution()
                    solving = True
                    solution_index = 0
                    auto_solve = True
                    status_message = "Solving..."
                elif scramble_button.collidepoint(event.pos):
                    status_message = cube.scramble(20)
                    solution = []
                    solving = False
                    auto_solve = False

            elif event.type == KEYDOWN:
                if event.key == K_s:
                    solution = cube.solution()
                    solving = True
                    solution_index = 0
                    auto_solve = True
                    status_message = "Solving..."
                elif event.key == K_r:
                    status_message = cube.scramble(20)
                    solution = []
                    solving = False
                    auto_solve = False

        # If auto-solving, apply moves one at a time (non-blocking pacing)
        if solving and auto_solve:
            if solution_index < len(solution):
                if pygame.time.get_ticks() >= next_move_time:
                    move = solution[solution_index]
                    cube.apply_move(move)
                    solution_index += 1
                    # Schedule the next move without blocking the event loop.
                    # Halved from 500ms -> 250ms when --autoplay is on so the
                    # solver runs at ~2x normal pace.
                    next_move_time = pygame.time.get_ticks() + (250 if autoplay else 500)
            else:
                if not cube.is_solved():
                    raise RuntimeError("Cube solution did not restore the solved state")
                status_message = "Solved Successfully!"
                solving = False
                # Autoplay loop: scramble + solve again
                if autoplay:
                    # T-000117: print outcome (rubiks autoplay always reaches solve -> WIN).
                    elapsed = time.monotonic() - round_start_time
                    print(f"[rubiks_cube] WIN in {elapsed:.2f}s", flush=True)
                    status_message = cube.scramble(20)
                    solution = cube.solution()
                    solving = True
                    solution_index = 0
                    auto_solve = True
                    status_message = "Autoplay: Solving..."
                    round_start_time = time.monotonic()

        draw_interface()  # Update display each frame
        clock.tick(10)

if __name__ == "__main__":
    main()
