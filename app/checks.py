"""
Checks run before the bot starts, so a wrong key gives a plain message instead of a crash.
The Discord token is not checked here: the bot's own login checks it.
"""
import urllib.error
import urllib.request
from dataclasses import dataclass, field

import anthropic
import httpx
import httpx2
import openai
from google import genai
from google.genai import errors as genai_errors

from config.settings import AI_BASE_URL
from config.user_settings import PROVIDERS

REQUIRED = ("discord_token", "api_key", "model")
FILL_IN = "Please fill this in."


@dataclass
class CheckResult:
    errors: dict = field(default_factory=dict)    # field name -> message; any error blocks Start
    warnings: dict = field(default_factory=dict)  # field name -> message; shown, does not block

    @property
    def ok(self):
        return not self.errors


def list_model_ids(provider, api_key):
    """Model IDs the provider offers to this key. Raises the SDK's own errors."""
    if provider == "openai":
        return [m.id for m in openai.OpenAI(api_key=api_key, base_url=AI_BASE_URL).models.list()]
    if provider == "anthropic":
        return [m.id for m in anthropic.Anthropic(api_key=api_key).models.list()]
    # Keep the client in a variable: if it is garbage-collected, it closes the connection the list still needs
    client = genai.Client(api_key=api_key)
    return [m.name.removeprefix("models/") for m in client.models.list()]


def is_rejected_key(error):
    if isinstance(error, (openai.AuthenticationError, openai.PermissionDeniedError,
                          anthropic.AuthenticationError, anthropic.PermissionDeniedError)):
        return True
    return isinstance(error, genai_errors.ClientError) and error.code in (400, 401, 403)


def check_api_key(settings, result):
    label = PROVIDERS[settings.provider]
    try:
        model_ids = list_model_ids(settings.provider, settings.api_key)
    # google-genai uses httpx2, OpenAI and Anthropic wrap httpx; all mean the provider is unreachable
    except (openai.APIConnectionError, anthropic.APIConnectionError, httpx.HTTPError, httpx2.HTTPError, OSError):
        result.errors["api_key"] = f"Could not reach {label}. Check your internet connection."
        return
    except Exception as e:
        if is_rejected_key(e):
            result.errors["api_key"] = "This API key was rejected."
        else:
            result.warnings["api_key"] = f"Could not check this key with {label} ({type(e).__name__}); starting anyway"
        return
    # Some providers accept aliases they do not list, so an unknown name only warns
    if AI_BASE_URL is None and settings.model not in model_ids:
        result.warnings["model"] = f"This provider lists no model named {settings.model}; starting anyway"


def check_hf_token(token, result):
    request = urllib.request.Request("https://huggingface.co/api/whoami-v2",
                                     headers={"Authorization": f"Bearer {token}"})
    try:
        with urllib.request.urlopen(request, timeout=15):
            pass
    except urllib.error.HTTPError as e:
        if e.code == 401:
            result.errors["hf_token"] = "This Hugging Face token was rejected."
        else:
            result.warnings["hf_token"] = f"Could not check this token (HTTP {e.code}); starting anyway"
    except (urllib.error.URLError, OSError):
        result.errors["hf_token"] = "Could not reach Hugging Face. Check your internet connection."


def check_settings(settings):
    """Check everything the window asks for, except the Discord token. Blocking: run off the UI thread."""
    result = CheckResult()
    for name in REQUIRED:
        if not getattr(settings, name):
            result.errors[name] = FILL_IN
    if settings.provider not in PROVIDERS:
        result.errors["provider"] = "Please pick a provider from the list."
    if "api_key" not in result.errors and "provider" not in result.errors:
        check_api_key(settings, result)
    if settings.owner_id and not settings.owner_id.isdigit():
        result.errors["owner_id"] = "This must be the number Discord copies with Copy User ID, not your username."
    if settings.hf_token:
        check_hf_token(settings.hf_token, result)
    return result
