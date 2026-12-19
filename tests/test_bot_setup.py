import asyncio
import subprocess
import sys
import unittest
from pathlib import Path

from bot import ai_service, image_service
from bot.client import create_client
from bot.image_service import ImageGenerationError, generate_image
from config.user_settings import UserSettings

SPEAKER_1 = {"id": "1", "name": "a", "display_name": "A"}
SPEAKER_2 = {"id": "2", "name": "b", "display_name": "B"}


def system_text(settings, speaker):
    ai_service.configure(settings)
    return ai_service.build_system_message(speaker, "").content


class OwnerPromptTest(unittest.TestCase):
    def test_owner_gets_owner_prompt(self):
        settings = UserSettings(api_key="k", owner_name="Ann", owner_id="1")
        self.assertIn("Ann, your master", system_text(settings, SPEAKER_1))
        other = system_text(settings, SPEAKER_2)
        self.assertIn("is NOT Ann", other)
        self.assertNotIn("ID: 1", other)

    def test_no_owner_name_means_no_owner_text(self):
        text = system_text(UserSettings(api_key="k", owner_name="", owner_id="1"), SPEAKER_1)
        self.assertNotIn("master", text)
        self.assertNotIn("NOT", text)

    def test_personality_in_prompt(self):
        self.assertIn("I am Bob.", system_text(UserSettings(api_key="k", personality="I am Bob."), SPEAKER_1))


class ImageGenerationTest(unittest.TestCase):
    def test_image_generation_off_without_token(self):
        image_service.configure(UserSettings(hf_token=""))
        with self.assertRaises(ImageGenerationError) as caught:
            asyncio.run(generate_image("cat"))
        self.assertEqual(str(caught.exception), "Image generation is not set up.")


class ClientTest(unittest.TestCase):
    def test_create_client_returns_new_client(self):
        first = create_client(UserSettings(api_key="k"))
        second = create_client(UserSettings(api_key="k"))
        self.assertIsNot(first, second)
        self.assertFalse(first.allowed_mentions.everyone)
        self.assertFalse(second.allowed_mentions.everyone)

    def test_no_voice_warning(self):
        code = ("import logging; logging.basicConfig(); from bot.client import create_client; "
                "from config.user_settings import UserSettings; create_client(UserSettings(api_key='k'))")
        result = subprocess.run([sys.executable, "-c", code], cwd=Path(__file__).resolve().parent.parent,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("PyNaCl", result.stderr)


if __name__ == "__main__":
    unittest.main()
