"""
Image generation module for Discord self-bot
"""
import os
import aiohttp
from config.settings import (
    IMAGE_GENERATION_MODEL,
    IMAGE_GENERATION_GUIDANCE_SCALE,
    IMAGE_GENERATION_NUM_INFERENCE_STEPS,
    IMAGE_GENERATION_TIMEOUT_SECONDS
)

class ImageGenerationError(Exception):
    """A failure whose message is safe to show in the channel."""

async def generate_image(prompt):
    """Generate an image with the Hugging Face Inference API. Returns (image bytes, file extension)."""
    url = f"https://router.huggingface.co/hf-inference/models/{IMAGE_GENERATION_MODEL}"
    headers = {"Authorization": f"Bearer {os.getenv('HF_API_TOKEN')}"}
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
                print(f"Image API error {response.status}: {body[:500].decode('utf-8', 'replace')}")
                raise ImageGenerationError(f"The image service returned an error ({response.status}). Please try again later.")
            return body, '.' + response.content_type.split('/')[1]
