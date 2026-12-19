"""
Discord event handlers
"""
import time
from bot.commands import (
    handle_help_command,
    handle_text_command,
    handle_image_command,
    handle_image_generation_command
)
from config.settings import REPLY_COOLDOWN_SECONDS

# shortcut: never pruned, one float per user who ever mentioned you; fine for one account.
last_reply = {}

async def on_ready(client):
    """Called when the client has successfully connected to Discord."""
    print(f'Logged in as {client.user.name} (ID: {client.user.id})')
    print('------')
    print('Ready to respond to messages..')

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
