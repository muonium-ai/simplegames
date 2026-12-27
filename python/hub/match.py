"""A desktop view for the existing chess-game players."""
import argparse
import random
import runpy
import sys

from play import ROOT


def show_match(seed=None, engine="minimax"):
    import chess
    import pygame
    random.seed(seed)
    folder = ROOT / "chess-game"
    sys.path.insert(0, str(folder))
    build = runpy.run_path(str(folder / "main.py"))["build_player"]
    players = {side: build(engine, 2) for side in chess.COLORS}
    board = chess.Board()
    pygame.init()
    screen = pygame.display.set_mode((640, 720))
    pygame.display.set_caption("Chess engines")
    font = pygame.font.SysFont("Apple Symbols,Segoe UI Symbol,DejaVu Sans", 65)
    label = pygame.font.Font(None, 31)
    clock = pygame.time.Clock()
    paused = False
    next_turn = 0
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                paused = not paused
        now = pygame.time.get_ticks()
        if not paused and not board.is_game_over() and now >= next_turn:
            move = players[board.turn].make_move(board)
            board.push(move)
            next_turn = now + 480
        screen.fill("#14162a")
        status = board.result() if board.is_game_over() else "Paused" if paused else f"Move {board.fullmove_number}"
        screen.blit(label.render(f"{engine.title()}   /   {status}", True, "#bcf2a1"), (20, 30))
        screen.blit(label.render("Space   Pause      Esc   Exit", True, "#ffffff"), (355, 30))
        for i in chess.SQUARES:
            x, y = i % 8, 7 - i // 8
            rect = pygame.Rect(x * 80, 80 + y * 80, 80, 80)
            fill = "#98a8c6" if (x+y) % 2 else "#e9edf9"
            if board.move_stack and i in (board.peek().from_square, board.peek().to_square):
                fill = "#bcf2a1"
            pygame.draw.rect(screen, fill, rect)
            piece = board.piece_at(i)
            if piece:
                tile = font.render(piece.unicode_symbol(), True, "#14162a")
                screen.blit(tile, tile.get_rect(center=rect.center))
        pygame.display.flip()
        clock.tick(30)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int)
    parser.add_argument("--engine", choices=("minimax", "random"), default="minimax")
    options = parser.parse_args()
    show_match(options.seed, options.engine)
