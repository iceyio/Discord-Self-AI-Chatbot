"""
AI chat models (Gemini, OpenAI or Claude)
"""
import os
import io
import base64
from PIL import Image
from langchain_anthropic import ChatAnthropic
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from config.owner import OWNER_ID, OWNER_PROMPT, OTHER_USER_PROMPT
from config.settings import (
    SYSTEM_PROMPT,
    AI_PROVIDER,
    AI_MODEL,
    AI_BASE_URL,
    AI_TEMPERATURE,
    AI_MAX_OUTPUT_TOKENS,
    API_KEY_ENV_VARS,
    GEMINI_SAFETY_SETTINGS,
    MAX_IMAGE_BYTES
)

def create_model():
    """Create the chat model for AI_PROVIDER."""
    options = {
        "model": AI_MODEL,
        "api_key": os.getenv(API_KEY_ENV_VARS[AI_PROVIDER]),
        "max_tokens": AI_MAX_OUTPUT_TOKENS,
        "temperature": AI_TEMPERATURE,  # None leaves it out, so the provider's own default applies
    }
    if AI_PROVIDER == "google":
        return ChatGoogleGenerativeAI(safety_settings=GEMINI_SAFETY_SETTINGS, **options)
    if AI_PROVIDER == "openai":
        return ChatOpenAI(base_url=AI_BASE_URL, **options)
    return ChatAnthropic(**options)

model = create_model()

def build_system_message(user_info, channel_context):
    """System prompt for one request: who is speaking (decided in code) and recent channel messages."""
    owner_text = OWNER_PROMPT if user_info['id'] == OWNER_ID else OTHER_USER_PROMPT
    prompt = f"{SYSTEM_PROMPT}\n{owner_text}\nYou are speaking with {user_info['display_name']} (username: {user_info['name']})."
    if channel_context:
        prompt += f"\n\nRecent channel conversation for context:\n{channel_context}"
    return SystemMessage(content=prompt)

async def process_text_query(conversation_memory, query, channel_context, user_info):
    """Process a text query"""
    current_message = HumanMessage(content=query)
    response = await model.ainvoke(
        [build_system_message(user_info, channel_context), *conversation_memory, current_message]
    )
    # Only the user's own text is remembered; channel context is rebuilt fresh each time.
    conversation_memory.extend([current_message, response])
    return response.text or "I couldn't come up with a reply. Please try again."

def to_png_base64(data):
    """Re-encode any image Discord accepts (GIF, BMP, CMYK JPEG...) as PNG, which Gemini accepts."""
    buffer = io.BytesIO()
    Image.open(io.BytesIO(data)).convert('RGB').save(buffer, 'PNG')
    return base64.b64encode(buffer.getvalue()).decode()

async def process_image_query(prompt, attachments, channel_context, user_info):
    """Process images"""
    parts = [{"type": "text", "text": prompt or "Describe this image in detail."}]
    for attachment in attachments:
        if not (attachment.content_type or '').startswith('image/') or attachment.size > MAX_IMAGE_BYTES:
            continue
        parts.append({"type": "image", "base64": to_png_base64(await attachment.read()), "mime_type": "image/png"})

    if len(parts) == 1:
        return f"No valid images were processed. Images must be under {MAX_IMAGE_BYTES // (1024 * 1024)} MB."

    response = await model.ainvoke([build_system_message(user_info, channel_context), HumanMessage(content=parts)])
    return response.text or "Couldn't interpret the image(s). Please try again."
