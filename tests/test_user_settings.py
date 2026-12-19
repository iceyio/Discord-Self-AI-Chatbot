import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from config.user_settings import (
    UserSettings,
    from_form,
    import_env,
    load_settings,
    save_settings,
    settings_path,
)


class SettingsFileTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.path = self.tmp / "DiscordSelfAIChatbot" / "settings.json"

    def tearDown(self):
        self._tmp.cleanup()

    def test_round_trip(self):
        save_settings(UserSettings(discord_token="t", owner_name="Me"), self.path)
        self.assertEqual(load_settings(self.path), UserSettings(discord_token="t", owner_name="Me"))

    def test_missing_file_returns_none(self):
        self.assertIsNone(load_settings(self.tmp / "nope.json"))

    def test_corrupt_file_returns_none(self):
        bad = self.tmp / "bad.json"
        bad.write_text('{"discord_token": ')
        self.assertIsNone(load_settings(bad))
        bad.write_text("[]")
        self.assertIsNone(load_settings(bad))

    def test_unknown_and_missing_keys(self):
        f = self.tmp / "s.json"
        f.write_text('{"discord_token": "t", "old_key": 1}')
        self.assertEqual(load_settings(f), UserSettings(discord_token="t"))

    @unittest.skipIf(os.name == "nt", "POSIX permissions only")
    def test_file_is_private(self):
        save_settings(UserSettings(), self.path)
        self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), 0o600)


class PathTest(unittest.TestCase):
    def path_for(self, platform, env):
        with mock.patch("sys.platform", platform), mock.patch.dict(os.environ, env, clear=True):
            return settings_path()

    def test_paths_per_platform(self):
        self.assertEqual(self.path_for("win32", {"APPDATA": "C:\\x"}),
                         Path("C:\\x", "DiscordSelfAIChatbot", "settings.json"))
        self.assertEqual(self.path_for("darwin", {"HOME": "/home/u"}),
                         Path("/home/u/Library/Application Support/DiscordSelfAIChatbot/settings.json"))
        self.assertEqual(self.path_for("linux", {"HOME": "/home/u", "XDG_CONFIG_HOME": "/cfg"}),
                         Path("/cfg/DiscordSelfAIChatbot/settings.json"))
        self.assertEqual(self.path_for("linux", {"HOME": "/home/u"}),
                         Path("/home/u/.config/DiscordSelfAIChatbot/settings.json"))


class FormAndEnvTest(unittest.TestCase):
    def test_from_form_strips_except_personality(self):
        s = from_form({"discord_token": " t\n", "provider": "google", "api_key": " k ", "model": "m ",
                       "hf_token": "", "owner_name": " Ann ", "owner_id": " 1 ", "personality": "  hi\n"})
        self.assertEqual((s.discord_token, s.api_key, s.model, s.owner_name, s.owner_id), ("t", "k", "m", "Ann", "1"))
        self.assertEqual(s.personality, "  hi\n")

    def test_import_env(self):
        with tempfile.TemporaryDirectory() as d:
            env = Path(d, ".env")
            env.write_text("DISCORD_TOKEN=d\nOPENAI_API_KEY=k\nHF_API_TOKEN=h\n")
            self.assertEqual(import_env(env), UserSettings(discord_token="d", provider="openai", api_key="k",
                                                           model="gpt-6.2-sol", hf_token="h"))
            self.assertIsNone(import_env(Path(d, "missing.env")))


if __name__ == "__main__":
    unittest.main()
