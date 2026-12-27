import unittest
from unittest.mock import patch

import pygame

from minesweeper import minesweeper as classic
from minesweeper import minesweeper_with_probability as probability


class BoardChecks:
    def setUp(self):
        # A test victory must never overwrite a player's saved progress.
        save = patch.object(classic, "save_progress")
        save.start()
        self.addCleanup(save.stop)
        self.addCleanup(pygame.quit)
        self.game = self.module.Minesweeper()
        self.game.reset_game(1)
        self.state = self.module.CellState

    def position(self, x, y):
        size = self.module.CELL_SIZE
        return x * size + 1, self.module.HEADER_HEIGHT + y * size + 1

    def test_first_hint_places_mines_only_once(self):
        game = self.game
        with patch.object(game, "place_mines", wraps=game.place_mines) as place:
            game.hint()
            self.assertFalse(game.first_click)
            game.hint()
            place.assert_called_once()
        cells = [cell for row in game.grid for cell in row]
        mines = [cell for cell in cells if cell.is_mine]
        self.assertEqual(len(mines), self.module.MINE_COUNT)
        self.assertTrue(all(cell.state == self.state.HIDDEN for cell in mines))
        self.assertTrue(any(cell.state == self.state.REVEALED for cell in cells))
        self.assertEqual(game.hints_used, 2)

    def test_last_safe_cell_wins_with_one_flag(self):
        game = self.game
        game.place_mines(0, 0)
        game.first_click = False
        for row in game.grid:
            for cell in row:
                if not cell.is_mine:
                    cell.state = self.state.REVEALED
        game.grid[0][0].state = self.state.HIDDEN
        mine = next(cell for row in game.grid for cell in row if cell.is_mine)
        mine.state = self.state.FLAGGED
        game.mines_remaining -= 1
        self.assertFalse(game.check_victory())
        game.handle_click(self.position(0, 0))
        self.assertTrue(game.victory)
        self.assertTrue(game.game_over)

    def test_last_correct_flag_wins(self):
        game = self.game
        game.handle_click(self.position(0, 0))
        for y, row in enumerate(game.grid):
            for x, cell in enumerate(row):
                if cell.is_mine:
                    game.handle_click(self.position(x, y), right_click=True)
        self.assertTrue(game.victory)
        self.assertGreater(game.count_hidden(), 0)

    def test_wrong_flag_during_chord_loses(self):
        game = self.game
        game.first_click = False
        corner = game.grid[0][0]
        corner.state = self.state.REVEALED
        corner.neighbor_mines = 1
        game.grid[0][1].is_mine = True
        game.handle_click(self.position(0, 1), right_click=True)
        game.handle_both_clicks(self.position(0, 0))
        self.assertTrue(game.game_over)
        self.assertFalse(game.victory)
        self.assertEqual(game.grid[0][1].state, self.state.REVEALED)


class ClassicTests(BoardChecks, unittest.TestCase):
    module = classic


class ProbabilityTests(BoardChecks, unittest.TestCase):
    module = probability


class DifficultyTests(unittest.TestCase):
    def test_changing_difficulty_does_not_resize_another_board(self):
        self.addCleanup(pygame.quit)
        beginner = classic.Minesweeper("Beginner")
        expert = classic.Minesweeper("Expert")
        beginner.reset_game(3)
        self.assertEqual((beginner.GRID_WIDTH, beginner.mine_count), (9, 10))
        self.assertEqual((expert.GRID_WIDTH, expert.mine_count), (30, 99))
        expert.draw()
