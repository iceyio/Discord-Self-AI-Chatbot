"""
Discord event handlers
"""
import logging
import time
from bot.commands import (
    handle_help_command,
    handle_text_command,
    handle_image_command,
    handle_image_generation_command
)
from config.settings import REPLY_COOLDOWN_SECONDS

log = logging.getLogger("bot")

# shortcut: never pruned, one float per user who ever mentioned you; fine for one account.
last_reply = {}

async def on_ready(client, callback=None):
    """Called when the client has successfully connected to Discord."""
    log.info(f"Running as {client.user.name}")
    if callback:
        callback(client.user.name)

async def on_message(client, message):
    """Process incoming messages."""
    # Only react when someone else mentions this account
    if message.author.id == client.user.id or client.user not in message.mentions:
        return

    # One reply per user per cooldown window, so nobody can spam replies out of this account
    now = time.monotonic()
    if now - last_reply.get(message.author.id, float('-inf')) < REPLY_COOLDOWN_SECONDS:
        return
    last_reply[message.author.id] = now

    content = message.content.replace(f'<@{client.user.id}>', '').strip()

    if content.lower() == 'help':
        await handle_help_command(message)
    elif content.lower().startswith('imagine '):
        await handle_image_generation_command(message, content.split(' ', 1)[1].strip())
    elif message.attachments:
        await handle_image_command(message, content)
    else:
        await handle_text_command(message, content)

    where = f"#{message.channel.name}" if getattr(message.channel, "name", None) else "a DM"
    log.info(f"Replied to {message.author.name} in {where}")
