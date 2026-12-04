import os

import httpx
from dotenv import load_dotenv

# Read the token from the .env file
load_dotenv()
bot_token = os.getenv("DISCORD_BOT_TOKEN")

if not bot_token:
    raise SystemExit("Token not found in .env")

api_url = "https://discord.com/api/v10"
headers = {
    "Authorization": f"Bot {bot_token}",
    "User-Agent": "DiscordBot (https://github.com/AkshitMunjal, 0.1)",
}

# Who is this bot?
bot_response = httpx.get(f"{api_url}/users/@me", headers=headers)
print("Bot status:", bot_response.status_code)
bot_data = bot_response.json()
print("Bot name:", bot_data.get("username"))

# Which servers is it in?
servers_response = httpx.get(f"{api_url}/users/@me/guilds", headers=headers)
print("Servers status:", servers_response.status_code)

if servers_response.status_code == 200:
    for server in servers_response.json():
        print("Server:", server["name"])