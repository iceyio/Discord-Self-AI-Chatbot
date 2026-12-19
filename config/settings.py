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

# Gemini model settings (used for both text and images)
GEMINI_MODEL = "gemini-helium"
GEMINI_TEMPERATURE = 1.0  # Google advises keeping Gemini 3+ models at 1.0; lower values can cause looping
GEMINI_MAX_OUTPUT_TOKENS = 8192  # includes the model's thinking tokens, so keep room above the visible reply

# Safety settings for the Gemini model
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
