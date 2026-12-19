#!/usr/bin/env python3
""" Main entry point """
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from config.settings import AI_PROVIDER, API_KEY_ENV_VARS

if AI_PROVIDER not in API_KEY_ENV_VARS:
    raise ValueError(f"AI_PROVIDER must be one of {', '.join(API_KEY_ENV_VARS)}, not {AI_PROVIDER!r}")

required_env_vars = ['DISCORD_TOKEN', API_KEY_ENV_VARS[AI_PROVIDER], 'HF_API_TOKEN']
missing_vars = [var for var in required_env_vars if not os.getenv(var)]

if missing_vars:
    raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")

from bot.client import client

if __name__ == "__main__":
    client.run(os.getenv('DISCORD_TOKEN'))
