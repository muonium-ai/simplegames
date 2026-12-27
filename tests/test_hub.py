import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import pygame as pg

from hub.app import Hub
from hub.benchmark import compare
from hub.catalog import GALLERY, markdown
from hub.rounds import STRATEGIES, load_record, mine_game, record, run_round, save_record
from hub.ui import SIZE, font
from play import ROOT


class ComparisonTests(unittest.TestCase):
    def test_matching_opening_and_layout(self):
        layouts = []
        for name in STRATEGIES:
            def observe(board, label):
                if board.total_moves == 1:
                    layouts.append(tuple((c.is_mine, c.state) for row in board.grid for c in row))

            run_round(mine_game(name), 7, name, center=True, observe=observe)
        self.assertEqual(len(layouts), len(STRATEGIES))
        self.assertEqual(len(set(layouts)), 1)

    def test_summary_matches_replay(self):
        result = compare(42, 3)
        self.assertEqual(len(result["runs"]), 15)
        for row in result["summary"]:
            games = [r for r in result["runs"] if r["solver"] == row["solver"]]
            self.assertEqual([r["metrics"]["seed"] for r in games], [42, 43, 44])
            self.assertEqual(row["win_rate"], sum(r["outcome"] == "WIN" for r in games) / 3)
            replay, _, _ = record(games[0]["game"], 42, row["solver"], center=True)
            self.assertEqual(replay["metrics"], games[0]["metrics"])
            self.assertEqual(replay["outcome"], games[0]["outcome"])

    def test_saved_rounds_and_damage_detection(self):
        with TemporaryDirectory() as folder:
            for game, solver in [("2048", None), ("rubiks", None), ("minesweeper-solver", "random_solver"),
                                 ("minesweeper-probability", "probability")]:
                path = Path(folder) / f"{game}.json"
                data, timeline, _ = record(game, 17, solver)
                save_record(path, data)
                self.assertEqual(load_record(path), (data, timeline))
                with self.assertRaises(FileExistsError):
                    save_record(path, data)
                data["checksum"] += 1
                path.write_text(json.dumps(data))
                with self.assertRaisesRegex(ValueError, "differs"):
                    load_record(path)

    def test_record_verify_cli(self):
        with TemporaryDirectory() as folder:
            path = str(Path(folder) / "demo.json")
            result = subprocess.check_output([sys.executable, "play.py", "minesweeper", "--solver",
                                              "csp_solver", "--seed", "42", "--record", path], cwd=ROOT)
            self.assertEqual(json.loads(result)["metrics"]["seed"], 42)
            out = subprocess.check_output([sys.executable, "-m", "hub", "--verify", path], cwd=ROOT)
            self.assertIn(b"Verified", out)

    def test_catalog_is_current(self):
        self.assertEqual(markdown(), (ROOT / "CATALOG.md").read_text(encoding="utf-8"))


class DesktopTests(unittest.TestCase):
    def setUp(self):
        pg.init()
        self.addCleanup(pg.quit)
        self.addCleanup(font.cache_clear)
        self.hub = Hub(pg.display.set_mode(SIZE))

    def click(self, x, y):
        self.hub.draw((x, y))
        self.hub.event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=(x, y)))

    def test_browse_and_start(self):
        for i in range(len(GALLERY)):
            self.hub.index = i
            self.hub.draw((0, 0))
        self.click(114, 170)
        self.assertEqual({GALLERY[key].group for key in self.hub.games}, {"Arcade"})
        with patch("hub.app.subprocess.Popen") as start:
            self.click(985, 660)
            self.assertIn("--autoplay", start.call_args.args[0])
            self.click(850, 660)
            start.assert_called_once()

    def test_save_seek_and_reopen(self):
        with TemporaryDirectory() as folder, patch("hub.app.REPLAYS", Path(folder)):
            self.click(900, 604)
            self.assertIsNotNone(self.hub.viewer)
            self.click(569, 626)
            self.assertFalse(self.hub.viewer.playing)
            self.assertGreater(self.hub.viewer.index, 0)
            self.click(1000, 45)
            self.assertTrue(self.hub.viewer.saved)
            self.click(83, 48)
            self.click(742, 41)
            self.click(990, 216)
            self.assertEqual(self.hub.viewer.index, 0)
            self.assertTrue(self.hub.viewer.saved)

    def test_round_selection_in_lab(self):
        self.hub.navigate(1)
        self.hub.results = compare(42, 5)
        self.click(843, 400)
        self.assertTrue(self.hub.viewer.data["center"])
        self.assertEqual(self.hub.viewer.data["metrics"]["seed"], 42)
        self.hub.draw((0, 0))


class StartupTests(unittest.TestCase):
    def test_viewer_clock_runs_at_startup(self):
        from hub.__main__ import main

        def watch(app):
            app.new_replay("2048", 7, None)
            app.viewer.period = 1
            pg.time.wait(10)
            app.draw((0, 0))
            self.assertGreater(app.viewer.index, 0)

        with patch.object(sys, "argv", ["hub"]), patch.object(Hub, "run", watch):
            main()
