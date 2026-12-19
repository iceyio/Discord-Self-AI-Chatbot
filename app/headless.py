"""
Run the bot in a terminal from the saved settings (for servers with no screen).
Must not import tkinter: servers often do not have it.
"""
import asyncio
import logging
import sys

import discord

from app.checks import check_settings
from bot.client import create_client
from config.user_settings import FIELD_LABELS, load_settings, settings_path

LOGIN_FAILED = "This Discord token is wrong or expired."


async def run_bot(settings):
    client = create_client(settings)
    async with client:  # closes the connection on exit, including Ctrl+C
        await client.start(settings.discord_token)


def run_headless(path=None):
    """Run until Ctrl+C. Returns the process exit code."""
    path = path or settings_path()
    logging.basicConfig(level=logging.WARNING, format="%(message)s", stream=sys.stderr)
    logging.getLogger("bot").setLevel(logging.INFO)

    settings = load_settings(path)
    if settings is None:
        print(f"No settings found at {path}. Open the app on a computer with a screen, fill in the window "
              f"and press Start, then copy settings.json to this path.")
        return 1

    result = check_settings(settings)
    for name, message in result.warnings.items():
        print(f"{FIELD_LABELS[name]}: {message}")
    for name, message in result.errors.items():
        print(f"{FIELD_LABELS[name]}: {message}")
    if not result.ok:
        return 1

    print("Starting... Press Ctrl+C to stop.")
    try:
        asyncio.run(run_bot(settings))
    except discord.LoginFailure:
        print(LOGIN_FAILED)
        return 1
    except KeyboardInterrupt:
        print("Stopped.")
    return 0
