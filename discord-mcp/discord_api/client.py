import os

import httpx
from dotenv import load_dotenv
from mcp.server.mcpserver.exceptions import ToolError

load_dotenv()

API_URL = "https://discord.com/api/v10"


def get_headers():
    bot_token = os.getenv("DISCORD_BOT_TOKEN")

    if not bot_token:
        raise ToolError("DISCORD_BOT_TOKEN not found in .env")

    return {
        "Authorization": f"Bot {bot_token}",
        "User-Agent": "DiscordBot (https://github.com/AkshitMunjal, 0.1)",
    }


def send_request(method, path, body=None, files=None):
    full_url = API_URL + path
    headers = get_headers()

    try:
        # a file upload cannot be sent as json, so it goes as form data
        if files:
            response = httpx.request(method, full_url, headers=headers, data=body, files=files)
        else:
            response = httpx.request(method, full_url, headers=headers, json=body)
    except httpx.RequestError:
        raise ToolError("Could not reach Discord. Check the internet connection.")

    check_response(response)

    # 204 means success with nothing to return (used by reactions)
    if response.status_code == 204:
        return None

    return response.json()


def check_response(response):
    status = response.status_code

    if status < 400:
        return

    if status == 401:
        message = "Discord rejected the bot token. Check DISCORD_BOT_TOKEN in .env."
    elif status == 403:
        message = "The bot does not have permission to do this."
    elif status == 404:
        message = "Server, channel or message not found. Check the ID."
    elif status == 429:
        message = "Too many requests. Wait a few seconds and try again."
    else:
        message = f"Discord returned error {status}: {response.text}"

    raise ToolError(message)


def get_from_discord(path):
    return send_request("GET", path)


def post_to_discord(path, body):
    return send_request("POST", path, body)


def put_to_discord(path):
    return send_request("PUT", path)


def patch_to_discord(path, body):
    return send_request("PATCH", path, body)


def delete_from_discord(path):
    return send_request("DELETE", path)


def post_file_to_discord(path, form_fields, files):
    return send_request("POST", path, form_fields, files)
