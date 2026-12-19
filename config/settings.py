"""
Configuration settings for the Discord bot
"""
from langchain_google_genai import HarmCategory, HarmBlockThreshold
from config.personality import PERSONALITY

# System prompt for the AI
SYSTEM_PROMPT = f"""
You are a helpful and knowledgeable AI assistant.
Your personality traits:
- You provide information concisely
- You explain complex topics in simple terms
- You respond directly without unnecessary disclaimers
Important: Keep your responses brief, especially in casual conversations. Use 1-3 sentences when possible.
Only provide detailed explanations when specifically asked for in-depth information.
When sharing code, always format it using triple backticks with the appropriate language identifier. For example:
```py
# This is Python code
def hello_world():
    print("Hello, world!")
```
{PERSONALITY}
"""

# AI model settings (one model handles both text and images, so it must accept images)
# AI_PROVIDER is "google" (Gemini), "openai" or "anthropic" (Claude).
# Put that provider's key in .env, under the name API_KEY_ENV_VARS gives below.
AI_PROVIDER = "google"
AI_MODEL = "gemini-helium"  # e.g. "gpt-6.2-sol" for openai, "claude-sonnet-5-5" for anthropic
AI_BASE_URL = None  # openai only: URL of an OpenAI-compatible server, e.g. OpenRouter or a local Ollama
AI_TEMPERATURE = None  # None keeps the provider's default (Google advises 1.0 for Gemini 3+)
AI_MAX_OUTPUT_TOKENS = 8192  # includes thinking tokens, so keep room above the visible reply

API_KEY_ENV_VARS = {
    "google": "GEMINI_API_KEY",
    "openai": "OPENAI_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
}

# Safety settings (Gemini only)
GEMINI_SAFETY_SETTINGS = {
    HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE
}

# Image analysis settings
MAX_IMAGE_BYTES = 10 * 1024 * 1024  # larger attachments are skipped

# Image generation settings (model must be served by Hugging Face's hf-inference provider)
IMAGE_GENERATION_MODEL = "stabilityai/stable-diffusion-3-medium-diffusers"
IMAGE_GENERATION_GUIDANCE_SCALE = 7.0
IMAGE_GENERATION_NUM_INFERENCE_STEPS = 28
IMAGE_GENERATION_TIMEOUT_SECONDS = 120

# Discord bot settings
MAX_MESSAGE_LENGTH = 2000
CHUNK_SIZE = 1900
MESSAGE_CHUNK_SUFFIX = " (continued...)"
REPLY_COOLDOWN_SECONDS = 10  # mentions from the same user inside this window are ignored

# Conversation memory settings
MAX_USER_MESSAGES = 100  # keep even: messages are stored in question/answer pairs
MAX_CONTEXT_MESSAGES = 10
