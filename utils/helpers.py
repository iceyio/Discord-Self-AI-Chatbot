"""
General utility functions
"""
from config.settings import CHUNK_SIZE, MAX_MESSAGE_LENGTH, MESSAGE_CHUNK_SUFFIX

def split_message(content):
    """Split text into Discord-sized chunks, cutting at line breaks when possible. Never changes a character."""
    if len(content) <= MAX_MESSAGE_LENGTH:
        return [content] if content.strip() else []

    chunks = []
    while len(content) > CHUNK_SIZE:
        cut = content.rfind('\n', 1, CHUNK_SIZE) + 1 or CHUNK_SIZE
        chunks.append(content[:cut])
        content = content[cut:]
    chunks.append(content)
    # Discord rejects messages that are only whitespace
    return [chunk for chunk in chunks if chunk.strip()]

async def send_chunked_message(channel, content):
    """Send a long message in chunks"""
    chunks = split_message(content)
    for i, chunk in enumerate(chunks):
        await channel.send(chunk + (MESSAGE_CHUNK_SUFFIX if i < len(chunks) - 1 else ""))

def extract_user_info(user):
    """Extract information about the Discord user."""
    return {
        'id': str(user.id),
        'name': user.name,
        'display_name': getattr(user, 'display_name', user.name),
    }
