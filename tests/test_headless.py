import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import app.headless
from app.checks import CheckResult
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

    def test_corrupt_settings_exits_1(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d, "settings.json")
            path.write_text('{"discord_token": ')
            code, output = run_captured(path)
        self.assertEqual(code, 1)
        self.assertIn("could not be read", output)
        self.assertNotIn("No settings found", output)

    def test_runtime_error_is_one_plain_line(self):
        async def broken(settings):
            raise RuntimeError("Could not resolve host: discord.com")

        with tempfile.TemporaryDirectory() as d:
            path = Path(d, "settings.json")
            save_settings(UserSettings(discord_token="d", api_key="k"), path)
            with mock.patch.object(app.headless, "check_settings", return_value=CheckResult()), \
                    mock.patch.object(app.headless, "run_bot", broken):
                code, output = run_captured(path)
        self.assertEqual(code, 1)
        self.assertIn("The bot stopped: RuntimeError: Could not resolve host: discord.com", output)
        self.assertNotIn("Traceback", output)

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
