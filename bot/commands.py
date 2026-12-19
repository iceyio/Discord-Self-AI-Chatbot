"""
Bot commands
"""
import io
import discord
from bot.memory import get_user_memory, get_channel_context
from bot.ai_service import process_text_query, process_image_query
from bot.image_service import generate_image, ImageGenerationError
from utils.helpers import send_chunked_message, extract_user_info

GENERIC_ERROR = "Sorry, something went wrong. Please try again."

async def handle_help_command(message):
    """Display help message."""
    help_text = (
        "**How to use me**\n"
        "`help` - Show this help message\n"
        "`your text` - Chat with the bot\n"
        "`prompt + image attachment` - Analyze an image\n"
        "`imagine` - Generate an image\n"
    )
    await message.channel.send(help_text)

async def handle_text_command(message, query):
    """Handle text messages."""
    if not query:
        await message.channel.send("Please provide a message after mentioning me.")
        return

    try:
        response_content = await process_text_query(
            get_user_memory(str(message.author.id)),
            query,
            await get_channel_context(message),
            extract_user_info(message.author)
        )
        await send_chunked_message(message.channel, response_content)

    except Exception as e:
        print(f"Error in text processing: {e!r}")
        await message.channel.send(GENERIC_ERROR)

async def handle_image_command(message, prompt):
    """Handle computer vision."""
    attachments = message.attachments

    try:
        if len(attachments) > 1:
            await message.channel.send(f"Processing {len(attachments)} attachments...")

        response_text = await process_image_query(
            prompt,
            attachments,
            await get_channel_context(message),
            extract_user_info(message.author)
        )
        await send_chunked_message(message.channel, response_text)

    except Exception as e:
        print(f"Error in image processing: {e!r}")
        await message.channel.send(GENERIC_ERROR)

async def handle_image_generation_command(message, prompt):
    """Handle image generation."""
    if not prompt:
        await message.channel.send("Please provide a prompt for image generation.")
        return

    processing_msg = await message.channel.send("Generating image, please wait...")
    try:
        image_bytes, extension = await generate_image(prompt)
        picture = discord.File(io.BytesIO(image_bytes), filename=f"generated_image{extension}")
        # Truncate so the caption stays under Discord's 2000-character limit
        await message.channel.send(f"Generated image for prompt: *{prompt[:1900]}*", file=picture)

    except ImageGenerationError as e:
        await message.channel.send(str(e))
    except Exception as e:
        print(f"Image generation error: {e!r}")
        await message.channel.send(GENERIC_ERROR)
    finally:
        await processing_msg.delete()
