"""Checks that the Client ID and Client Secret in .env work with Twitch.

It asks Twitch for an access token and then makes one small request. It prints
only success or the error message. It never prints your Client ID, secret or token.
"""
import os
import sys
from pathlib import Path

import httpx
from dotenv import load_dotenv

TOKEN_URL = "https://id.twitch.tv/oauth2/token"
USERS_URL = "https://api.twitch.tv/helix/users"
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


def main():
    load_dotenv(ENV_FILE, encoding="utf-8-sig")
    client_id = os.getenv("TWITCH_CLIENT_ID", "").strip()
    secret = os.getenv("TWITCH_CLIENT_SECRET", "").strip()
    if not client_id or not secret:
        sys.exit("FAILED: TWITCH_CLIENT_ID or TWITCH_CLIENT_SECRET is empty. Fill both in the .env file.")

    data = {"client_id": client_id, "client_secret": secret, "grant_type": "client_credentials"}
    try:
        reply = httpx.post(TOKEN_URL, data=data, timeout=30)
    except httpx.HTTPError:
        sys.exit("FAILED: could not reach Twitch. Check your internet connection.")
    if reply.status_code != 200:
        try:
            message = reply.json().get("message", "")
        except ValueError:
            message = f"HTTP {reply.status_code}"
        sys.exit("FAILED: Twitch did not accept the login: " + message)

    token = reply.json()["access_token"]
    headers = {"Authorization": "Bearer " + token, "Client-Id": client_id}
    try:
        users = httpx.get(USERS_URL, params={"login": "twitch"}, headers=headers, timeout=30)
    except httpx.HTTPError:
        sys.exit("FAILED: could not reach Twitch. Check your internet connection.")
    if users.status_code != 200:
        sys.exit(f"FAILED: the token worked but a request failed with HTTP {users.status_code}.")

    items = users.json().get("data", [])
    name = items[0]["display_name"] if items else "(no user returned)"
    print("OK: the login works. Test channel name:", name)


if __name__ == "__main__":
    main()
