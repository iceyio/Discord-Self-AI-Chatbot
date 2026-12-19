import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from app.headless import run_headless
from config.user_settings import UserSettings, save_settings

ROOT = Path(__file__).resolve().parent.parent


def run_captured(path):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = run_headless(path)
    return code, out.getvalue()


class HeadlessTest(unittest.TestCase):
    def test_no_settings_exits_1(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d, "settings.json")
            code, output = run_captured(path)
        self.assertEqual(code, 1)
        self.assertIn("No settings found at", output)
        self.assertIn(str(path), output)

    def test_failed_check_exits_1(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d, "settings.json")
            save_settings(UserSettings(discord_token="d", api_key=""), path)
            code, output = run_captured(path)
        self.assertEqual(code, 1)
        self.assertIn("API key: Please fill this in.", output)

    def test_check_flag(self):
        result = subprocess.run([sys.executable, "main.py", "--check", "--no-window"], cwd=ROOT,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_no_window_does_not_import_tkinter(self):
        code = "import sys, app.headless; assert 'tkinter' not in sys.modules"
        result = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
