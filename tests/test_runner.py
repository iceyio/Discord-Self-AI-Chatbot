import asyncio
import threading
import unittest

import discord

from app.runner import BotRunner
from config.user_settings import UserSettings

SETTINGS = UserSettings(discord_token="secret-token", api_key="k")


class FakeClient:
    """Stands in for discord.Client: start() runs until close(), like a real connection."""

    def __init__(self, on_ready, fail_with=None):
        self.on_ready = on_ready
        self.fail_with = fail_with
        self.closed = None

    async def __aenter__(self):
        self.closed = asyncio.Event()
        return self

    async def __aexit__(self, *exc):
        await self.close()

    async def start(self, token):
        if self.fail_with:
            raise self.fail_with
        self.on_ready("me")
        await self.closed.wait()

    async def close(self):
        self.closed.set()


class RunnerTest(unittest.TestCase):
    def make_runner(self, fail_with=None):
        self.statuses = []
        self.ready = threading.Event()

        def record(status):
            self.statuses.append(status)
            if status.startswith("Running as"):
                self.ready.set()

        def create_client(settings, on_ready=None):
            return FakeClient(on_ready, fail_with)

        return BotRunner(create_client=create_client, on_status=record)

    def test_start_runs_once(self):
        runner = self.make_runner()
        self.assertTrue(runner.start(SETTINGS))
        self.assertTrue(self.ready.wait(5))
        self.assertFalse(runner.start(SETTINGS))
        runner.stop()
        self.assertIn("Starting...", self.statuses)
        self.assertIn("Running as me", self.statuses)

    def test_stop_stops(self):
        runner = self.make_runner()
        runner.start(SETTINGS)
        self.assertTrue(self.ready.wait(5))
        runner.stop()
        self.assertFalse(runner.running)
        self.assertEqual(self.statuses[-1], "Stopped")
        runner.stop()
        self.assertTrue(runner.start(SETTINGS))
        runner.stop()

    def test_stop_right_after_start(self):
        runner = self.make_runner()
        runner.start(SETTINGS)
        runner.stop()
        self.assertFalse(runner.running)
        self.assertEqual(self.statuses[-1], "Stopped")

    def test_login_failure_message_has_no_token(self):
        runner = self.make_runner(fail_with=discord.LoginFailure("Improper token has been passed."))
        with self.assertLogs("bot") as logs:
            runner.start(SETTINGS)
            runner.join(5)
        self.assertIn("This Discord token is wrong or expired.", [r.getMessage() for r in logs.records])
        self.assertFalse(any("secret-token" in r.getMessage() for r in logs.records))
        self.assertEqual(self.statuses[-1], "Stopped")


class ProviderChangeTest(unittest.TestCase):
    def test_model_after_provider_change(self):
        from app.window import model_after_provider_change
        self.assertEqual(model_after_provider_change("gemini-helium", "google", "openai"), "gpt-6.2-sol")
        self.assertEqual(model_after_provider_change("", "google", "anthropic"), "claude-sonnet-5-5")
        self.assertEqual(model_after_provider_change("my-model", "google", "openai"), "my-model")


if __name__ == "__main__":
    unittest.main()
