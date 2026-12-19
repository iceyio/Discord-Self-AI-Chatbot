"""
Conversation memory management
"""
from collections import defaultdict, deque
import discord
from config.settings import MAX_USER_MESSAGES, MAX_CONTEXT_MESSAGES

# shortcut: in-process only and never evicted; lost on restart. Fine for one account's chat partners.
user_convos = defaultdict(lambda: deque(maxlen=MAX_USER_MESSAGES))

def get_user_memory(user_id):
    """Get the user's past messages (question/answer pairs, oldest first)."""
    return user_convos[user_id]

async def get_channel_context(message):
    """Get the channel messages just before this one, oldest first."""
    history = [m async for m in message.channel.history(limit=MAX_CONTEXT_MESSAGES, before=message)]
    return "\n".join(
        f"{m.author.name}: {m.content}"
        for m in reversed(history)
        if m.content and not m.author.bot and m.type == discord.MessageType.default
    )
