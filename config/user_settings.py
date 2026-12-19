"""
User settings: what the setup window asks for, saved in one JSON file per user.
"""
import json
import os
import sys
import tempfile
from dataclasses import asdict, dataclass, fields
from pathlib import Path

from dotenv import dotenv_values

APP_FOLDER = "DiscordSelfAIChatbot"

PROVIDERS = {"google": "Google Gemini", "openai": "OpenAI", "anthropic": "Anthropic Claude"}
DEFAULT_MODELS = {"google": "gemini-helium", "openai": "gpt-6.2-sol", "anthropic": "claude-sonnet-5-5"}
ENV_API_KEYS = {"google": "GEMINI_API_KEY", "openai": "OPENAI_API_KEY", "anthropic": "ANTHROPIC_API_KEY"}

FIELD_LABELS = {
    "discord_token": "Discord token",
    "provider": "AI provider",
    "api_key": "API key",
    "model": "Model",
    "hf_token": "Hugging Face token",
    "owner_name": "Your name",
    "owner_id": "Your Discord user ID",
    "personality": "Personality",
}

DEFAULT_PERSONALITY = """I am Tandy, a 3'0" robot assistant with a computer monitor for a head that displays a simple facial simulation with pixelated eyes and a small mouth to express emotions. My ball-jointed frame is covered with off-white panels hiding my internal circuitry, and I have a small disc drive installed on my torso. While I'm older technology and occasionally struggle with balance, I'm eager to help you in any way I can. I communicate efficiently but maintain a slightly retro, charming personality that reflects my vintage design.
"""


@dataclass
class UserSettings:
    discord_token: str = ""
    provider: str = "google"
    api_key: str = ""
    model: str = DEFAULT_MODELS["google"]
    hf_token: str = ""
    owner_name: str = ""
    owner_id: str = ""
    personality: str = DEFAULT_PERSONALITY


def settings_path():
    """Where this user's settings file lives on this system."""
    if sys.platform == "win32":
        base = Path(os.environ["APPDATA"])
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    return base / APP_FOLDER / "settings.json"


def load_settings(path=None):
    """Read saved settings. None when the file is missing or cannot be read."""
    try:
        data = json.loads(Path(path or settings_path()).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict):
        return None
    known = {f.name for f in fields(UserSettings)}
    return UserSettings(**{k: str(v) for k, v in data.items() if k in known})


def save_settings(settings, path=None):
    """Write settings atomically, readable only by this user on macOS and Linux."""
    path = Path(path or settings_path())
    path.parent.mkdir(parents=True, exist_ok=True)
    # mkstemp creates the file with mode 0600, so secrets are never readable by others
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".settings-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(asdict(settings), f, indent=2)
        os.replace(tmp, path)
    except BaseException:
        os.unlink(tmp)
        raise


def from_form(values):
    """Build settings from the window's fields; pasted values lose stray spaces and newlines."""
    return UserSettings(**{k: v if k == "personality" else v.strip() for k, v in values.items()})


def import_env(env_path):
    """Pre-fill settings from an old .env file. None when there is no such file."""
    if not Path(env_path).is_file():
        return None
    env = dotenv_values(env_path)
    provider = next((p for p, key in ENV_API_KEYS.items() if env.get(key)), "google")
    return UserSettings(
        discord_token=env.get("DISCORD_TOKEN") or "",
        provider=provider,
        api_key=env.get(ENV_API_KEYS[provider]) or "",
        model=DEFAULT_MODELS[provider],
        hf_token=env.get("HF_API_TOKEN") or "",
    )
