import io
import types
import unittest
import urllib.error
from unittest import mock

import anthropic
import httpx
import httpx2
import openai

from app.checks import check_settings
from config.user_settings import UserSettings

REQUEST = httpx.Request("GET", "https://example.invalid")


def models(*names):
    return [types.SimpleNamespace(id=n, name=n) for n in names]


def settings(**changes):
    base = dict(discord_token="d", provider="google", api_key="k", model="gemini-helium", hf_token="")
    base.update(changes)
    return UserSettings(**base)


class CheckSettingsTest(unittest.TestCase):
    def test_empty_fields_block(self):
        with mock.patch("google.genai.Client") as client:
            result = check_settings(UserSettings(discord_token="", api_key=""))
        self.assertEqual(result.errors["discord_token"], "Please fill this in.")
        self.assertEqual(result.errors["api_key"], "Please fill this in.")
        self.assertFalse(result.ok)
        client.assert_not_called()

    def test_rejected_key(self):
        error = openai.AuthenticationError("bad key", response=httpx.Response(401, request=REQUEST), body=None)
        with mock.patch("openai.OpenAI") as client:
            client.return_value.models.list.side_effect = error
            result = check_settings(settings(provider="openai", model="gpt-6.2-sol"))
        self.assertEqual(result.errors["api_key"], "This API key was rejected.")

    def test_offline(self):
        with mock.patch("anthropic.Anthropic") as client:
            client.return_value.models.list.side_effect = anthropic.APIConnectionError(request=REQUEST)
            result = check_settings(settings(provider="anthropic", model="claude-sonnet-5-5"))
        self.assertEqual(result.errors["api_key"],
                         "Could not reach Anthropic Claude. Check your internet connection.")

    def test_offline_gemini(self):
        with mock.patch("google.genai.Client") as client:
            client.return_value.models.list.side_effect = httpx2.ConnectError("no network")
            result = check_settings(settings())
        self.assertEqual(result.errors["api_key"],
                         "Could not reach Google Gemini. Check your internet connection.")

    def test_owner_id_must_be_numeric(self):
        with mock.patch("google.genai.Client") as client:
            client.return_value.models.list.return_value = models("models/gemini-helium")
            result = check_settings(settings(owner_id="ann#1234"))
        self.assertEqual(result.errors["owner_id"],
                         "This must be the number Discord copies with Copy User ID, not your username.")

    def test_unknown_model_warns_only(self):
        with mock.patch("google.genai.Client") as client:
            client.return_value.models.list.return_value = models("models/gemini-other")
            result = check_settings(settings())
        self.assertTrue(result.ok)
        self.assertEqual(result.warnings["model"],
                         "This provider lists no model named gemini-helium; starting anyway")

    def test_known_model_no_warning(self):
        with mock.patch("google.genai.Client") as client:
            client.return_value.models.list.return_value = models("models/gemini-helium")
            result = check_settings(settings())
        self.assertTrue(result.ok)
        self.assertEqual(result.warnings, {})

    def test_hf_skipped_when_blank(self):
        with mock.patch("google.genai.Client") as client, mock.patch("urllib.request.urlopen") as urlopen:
            client.return_value.models.list.return_value = models("models/gemini-helium")
            check_settings(settings(hf_token=""))
        urlopen.assert_not_called()

    def test_hf_rejected(self):
        rejected = urllib.error.HTTPError("https://huggingface.co", 401, "Unauthorized", {}, io.BytesIO())
        with mock.patch("google.genai.Client") as client, mock.patch("urllib.request.urlopen", side_effect=rejected):
            client.return_value.models.list.return_value = models("models/gemini-helium")
            result = check_settings(settings(hf_token="h"))
        self.assertEqual(result.errors["hf_token"], "This Hugging Face token was rejected.")


if __name__ == "__main__":
    unittest.main()
