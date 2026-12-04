import os

import httpx
from dotenv import load_dotenv

load_dotenv()

API_URL = "https://discord.com/api/v10"


def get_headers():
    bot_token = os.getenv("DISCORD_BOT_TOKEN")

    if not bot_token:
        raise ValueError("DISCORD_BOT_TOKEN not found in .env")

    return {
        "Authorization": f"Bot {bot_token}",
        "User-Agent": "DiscordBot (https://github.com/AkshitMunjal, 0.1)",
    }


def get_from_discord(path):
    full_url = API_URL + path
    headers = get_headers()
    response = httpx.get(full_url, headers=headers)
    response.raise_for_status()
    return response.json()


def post_to_discord(path, body):
    full_url = API_URL + path
    headers = get_headers()
    response = httpx.post(full_url, headers=headers, json=body)
    response.raise_for_status()
    return response.json()
