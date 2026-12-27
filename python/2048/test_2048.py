# test_game.py
import unittest
from game_2048.game import Game2048

class TestGame2048(unittest.TestCase):
    def setUp(self):
        self.game = Game2048()

    def test_new_game(self):
        state = self.game.get_state()
        self.assertEqual(state['score'], 0)
        self.assertEqual(state['moves'], 0)
        tiles = [value for row in state['grid'] for value in row if value]
        self.assertEqual(len(tiles), 2)
        self.assertTrue(all(value in (2, 4) for value in tiles))
        self.assertEqual(state['max_tile'], max(tiles))

    def test_move(self):
        self.game.add_new_tile = lambda: None

        self.game.grid = [
            [2, 2, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0]
        ]

        self.game.move('RIGHT')
        self.assertEqual(self.game.grid[0][3], 4)

    def test_move_updates_score_and_moves(self):
        self.game.add_new_tile = lambda: None
        self.game.grid = [
            [2, 2, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0]
        ]

        moved = self.game.move('LEFT')

        self.assertTrue(moved)
        self.assertEqual(self.game.score, 4)
        self.assertEqual(self.game.total_moves, 1)
        self.assertEqual(self.game.grid[0], [4, 0, 0, 0])

    def test_noop_move_does_not_change_score_or_moves(self):
        self.game.add_new_tile = lambda: None
        self.game.grid = [
            [2, 0, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0]
        ]

        moved = self.game.move('LEFT')

        self.assertFalse(moved)
        self.assertEqual(self.game.score, 0)
        self.assertEqual(self.game.total_moves, 0)

    def test_game_over_detection(self):
        self.game.grid = [
            [2, 4, 2, 4],
            [4, 2, 4, 2],
            [2, 4, 2, 4],
            [4, 2, 4, 2],
        ]

        self.assertTrue(self.game.is_game_over())

    def test_preview_merges_once_and_preserves_state(self):
        self.game.grid = [[2, 2, 4, 4]] + [[0]*4 for _ in range(3)]
        original = [row[:] for row in self.game.grid]
        for direction, expected in (("LEFT", [4, 8, 0, 0]), ("RIGHT", [0, 0, 4, 8])):
            grid, score = self.game.preview(direction)
            self.assertEqual(grid[0], expected)
            self.assertEqual(score, 12)
            self.assertEqual(self.game.grid, original)
        self.game.grid = [list(row) for row in zip(*original)]
        for direction, expected in (("UP", [4, 8, 0, 0]), ("DOWN", [0, 0, 4, 8])):
            grid, score = self.game.preview(direction)
            self.assertEqual([row[0] for row in grid], expected)
            self.assertEqual(score, 12)
        self.assertEqual(self.game.score, 0)
        self.assertEqual(self.game.total_moves, 0)

    def test_milestone_and_win(self):
        self.game.grid = [[32768, 32768, 0, 0]] + [[0]*4 for _ in range(3)]
        self.game.move("LEFT")
        self.assertTrue(self.game.has_won())
        self.assertTrue(all(self.game.milestones.values()))
