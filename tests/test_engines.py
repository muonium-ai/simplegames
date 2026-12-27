import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from game_support import load_level, read_progress, save_level
from minesweeper.mine_engine import Board, CellState, SOLVERS
from play import GAMES, ROOT
from rubiks_cube.cube_engine import Cube, FACES


class EngineTests(unittest.TestCase):
    def test_first_open_and_seed_isolation(self):
        first = Board(9, 9, 10, seed=7)
        second = Board(9, 9, 10, seed=7)
        first.play(4, 4, "flag")
        first.play(4, 4)
        self.assertTrue(first.first_click)
        first.play(4, 4, "flag")
        first.play(4, 4)
        second.play(4, 4)
        self.assertEqual(first.grid, second.grid)
        self.assertEqual(first.grid[4][4].neighbor_mines, 0)
        self.assertEqual(first.grid[4][4].state, CellState.REVEALED)

    def test_cube_turns_and_solutions(self):
        for face in FACES:
            cube = Cube()
            cube.apply_move(face)
            cube.apply_move(face + "'")
            self.assertTrue(cube.is_solved())
            cube.apply_move(face + "2")
            self.assertFalse(cube.is_solved())
            cube.apply_move(face + "2")
            self.assertTrue(cube.is_solved())
        for seed in range(5):
            cube = Cube(seed)
            cube.scramble()
            for move in cube.solution():
                cube.apply_move(move)
            self.assertTrue(cube.is_solved())

    def test_headless_commands_are_repeatable_without_pygame(self):
        for name, solver in [("2048", None), ("rubiks", None)] + [
            ("minesweeper", s) for s in ("probability", *SOLVERS)
        ]:
            with self.subTest(game=name, solver=solver):
                cmd = [sys.executable, str(ROOT / "play.py"), name, "--headless", "--seed", "42"]
                if solver:
                    cmd.extend(["--solver", solver])
                rounds = []
                for _ in range(2):
                    result = json.loads(subprocess.check_output(cmd, timeout=10))
                    self.assertGreaterEqual(result.pop("elapsed"), 0)
                    self.assertEqual(result["metrics"]["seed"], 42)
                    self.assertGreater(result["metrics"]["moves"], 0)
                    self.assertEqual(result["solver"], solver)
                    self.assertIn(result["outcome"], ("WIN", "LOSS"))
                    rounds.append(result)
                self.assertEqual(*rounds)

    def test_launcher_paths(self):
        for path in GAMES.values():
            self.assertTrue((ROOT / path).is_file(), path)

    def test_unsupported_solver_fails_before_launch(self):
        result = subprocess.run([sys.executable, str(ROOT / "play.py"), "minesweeper",
                                 "--solver", "unknown"], capture_output=True, timeout=5)
        self.assertEqual(result.returncode, 2)


class ProgressTests(unittest.TestCase):
    def test_read_legacy_file_and_preserve_extra_fields(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "saved_progress.json"
            for malformed in ("{", "[]", '{"highest_level":null}'):
                path.write_text(malformed)
                self.assertEqual(load_level(path, 9), 1)
            path.write_text('{"highest_level":3,"other":true}')
            self.assertEqual(load_level(path, 9), 3)
            self.assertTrue(save_level(path, 20, 9))
            self.assertEqual(read_progress(path), {"highest_level": 9, "other": True})

    def test_failed_replace_keeps_original(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "saved_progress.json"
            save_level(path, 2, 9)
            with patch.object(Path, "replace", side_effect=OSError):
                self.assertFalse(save_level(path, 4, 9))
            self.assertEqual(load_level(path, 9), 2)
            self.assertEqual(list(path.parent.iterdir()), [path])
