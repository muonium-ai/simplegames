import os
from pathlib import Path
import subprocess
import unittest


class LauncherTests(unittest.TestCase):
    def test_exit_status(self):
        launcher = Path(__file__).resolve().parents[1] / "play-all-auto.sh"
        for command, status in [("true", 0), ("false", 1)]:
            with self.subTest(command=command):
                result = subprocess.run(
                    ["bash", str(launcher), "--from", "tetris"],
                    env={**os.environ, "PY": command, "TIMEOUT_SECS": "1"},
                    capture_output=True, text=True, timeout=5,
                )
                self.assertEqual(result.returncode, status, result.stdout + result.stderr)
                self.assertIn(f"failed:     {status}", result.stdout)
