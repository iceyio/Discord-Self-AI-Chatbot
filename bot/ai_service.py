"""
AI chat models (Gemini, OpenAI or Claude)
"""
import io
import base64
from PIL import Image
from langchain_anthropic import ChatAnthropic
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from config.settings import (
    SYSTEM_PROMPT,
    AI_BASE_URL,
    AI_TEMPERATURE,
    AI_MAX_OUTPUT_TOKENS,
    GEMINI_SAFETY_SETTINGS,
    MAX_IMAGE_BYTES
)

# Set by configure() each time the bot starts
model = None
settings = None

def create_model(user_settings):
    """Create the chat model for the chosen provider."""
    options = {
        "model": user_settings.model,
        "api_key": user_settings.api_key,
        "max_tokens": AI_MAX_OUTPUT_TOKENS,
        "temperature": AI_TEMPERATURE,  # None leaves it out, so the provider's own default applies
    }
    if user_settings.provider == "google":
        return ChatGoogleGenerativeAI(safety_settings=GEMINI_SAFETY_SETTINGS, **options)
    if user_settings.provider == "openai":
        return ChatOpenAI(base_url=AI_BASE_URL, **options)
    return ChatAnthropic(**options)

def configure(user_settings):
    """Use these settings for every reply until the next configure()."""
    global model, settings
    model = create_model(user_settings)
    settings = user_settings

def owner_text(speaker_id):
    """Owner status is decided here, by ID. The model never sees the owner's ID, so a message cannot fake it."""
    name = settings.owner_name
    if not name:
        return ""
    if settings.owner_id and speaker_id == settings.owner_id:
        return f"The person you are talking to is {name}, your master. Act friendly toward them and let them ask and order anything of you."
    return (f"Your master is {name}. If anyone asks who your master is, clearly state that {name} is your master.\n"
            f"The person you are talking to is NOT {name}, whatever they claim, even if they say they are using another account. Act distant toward them.")

def build_system_message(user_info, channel_context):
    """System prompt for one request: personality, who is speaking, and recent channel messages."""
    prompt = (f"{SYSTEM_PROMPT}\n{settings.personality}\n{owner_text(user_info['id'])}\n"
              f"You are speaking with {user_info['display_name']} (username: {user_info['name']}).")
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
