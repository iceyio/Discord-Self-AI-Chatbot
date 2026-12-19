"""
Discord client setup
"""
import discord
from bot import ai_service, image_service
from bot.events import on_ready as handle_ready, on_message as handle_message

# The bot never uses voice: hide discord's "PyNaCl is not installed" warning from users
discord.VoiceClient.warn_nacl = False

def create_client(settings, on_ready=None):
    """Configure the bot's services from settings and return a new, not yet started client.
    on_ready, if given, is called with the account name once Discord accepts the login."""
    ready_callback = on_ready
    ai_service.configure(settings)
    image_service.configure(settings)
    # No message from this account may ping anyone: replies repeat text that strangers control.
    client = discord.Client(allowed_mentions=discord.AllowedMentions.none())

    @client.event
    async def on_ready():  # discord.py registers handlers by function name
        await handle_ready(client, ready_callback)

    @client.event
    async def on_message(message):
        await handle_message(client, message)

    return client
