"""
Runs the bot in a background thread so the window stays responsive.
"""
import asyncio
import logging
import threading

import discord

from bot.client import create_client as default_create_client

log = logging.getLogger("bot")

LOGIN_FAILED = "This Discord token is wrong or expired."


class BotRunner:
    """At most one bot at a time. Status changes ("Starting...", "Running as <name>", "Stopped")
    go to on_status, called from the bot's thread."""

    def __init__(self, create_client=default_create_client, on_status=lambda status: None):
        self._create_client = create_client
        self._on_status = on_status
        self._thread = None
        self._loop = None
        self._task = None

    @property
    def running(self):
        return self._thread is not None and self._thread.is_alive()

    def start(self, settings):
        """Start the bot. False if it is already running."""
        if self.running:
            return False
        self._on_status("Starting...")
        # Loop and task exist before the thread starts, so stop() works even right after start()
        self._loop = asyncio.new_event_loop()
        self._task = self._loop.create_task(self._run(settings))
        self._thread = threading.Thread(target=self._thread_main, name="bot", daemon=True)
        self._thread.start()
        return True

    def stop(self, timeout=10):
        """Stop the bot and wait for it. Safe to call when it is not running."""
        if not self.running:
            return
        self._loop.call_soon_threadsafe(self._task.cancel)
        self.join(timeout)

    def join(self, timeout=None):
        """Wait for the bot thread to end."""
        if self._thread is not None:
            self._thread.join(timeout)

    async def _run(self, settings):
        client = self._create_client(settings, on_ready=lambda name: self._on_status(f"Running as {name}"))
        async with client:  # closes the connection on any exit, including stop()
            await client.start(settings.discord_token)

    def _thread_main(self):
        try:
            self._loop.run_until_complete(self._task)
        except asyncio.CancelledError:
            pass
        except discord.LoginFailure:
            log.error(LOGIN_FAILED)
        except Exception as e:  # shown as one plain line in the window, never a traceback
            log.error(f"The bot stopped: {type(e).__name__}: {e}")
        finally:
            self._loop.close()
            self._on_status("Stopped")
