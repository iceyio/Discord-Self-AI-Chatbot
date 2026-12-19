"""
Image generation module for Discord self-bot
"""
import logging
import aiohttp
from config.settings import (
    IMAGE_GENERATION_MODEL,
    IMAGE_GENERATION_GUIDANCE_SCALE,
    IMAGE_GENERATION_NUM_INFERENCE_STEPS,
    IMAGE_GENERATION_TIMEOUT_SECONDS
)

log = logging.getLogger("bot")

class ImageGenerationError(Exception):
    """A failure whose message is safe to show in the channel."""

# Set by configure() each time the bot starts; blank turns image generation off
hf_token = ""

def configure(user_settings):
    """Use this Hugging Face token until the next configure()."""
    global hf_token
    hf_token = user_settings.hf_token

async def generate_image(prompt):
    """Generate an image with the Hugging Face Inference API. Returns (image bytes, file extension)."""
    if not hf_token:
        raise ImageGenerationError("Image generation is not set up.")
    url = f"https://router.huggingface.co/hf-inference/models/{IMAGE_GENERATION_MODEL}"
    headers = {"Authorization": f"Bearer {hf_token}"}
    payload = {
        "inputs": prompt,
        "parameters": {
            "guidance_scale": IMAGE_GENERATION_GUIDANCE_SCALE,
            "num_inference_steps": IMAGE_GENERATION_NUM_INFERENCE_STEPS
        }
    }

    timeout = aiohttp.ClientTimeout(total=IMAGE_GENERATION_TIMEOUT_SECONDS)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.post(url, headers=headers, json=payload) as response:
            body = await response.read()
            if response.status == 401:
                raise ImageGenerationError("Invalid API token. Please check your Hugging Face API token.")
            if response.status == 429:
                raise ImageGenerationError("Rate limit exceeded. Please try again later.")
            if response.status != 200 or not response.content_type.startswith('image/'):
                log.error(f"Image API error {response.status}: {body[:500].decode('utf-8', 'replace')}")
                raise ImageGenerationError(f"The image service returned an error ({response.status}). Please try again later.")
            return body, '.' + response.content_type.split('/')[1]
