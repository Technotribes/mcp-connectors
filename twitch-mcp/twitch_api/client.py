"""Gets a Twitch access token and sends read requests to the Twitch API (Helix)."""
import os
import time
from pathlib import Path

import httpx
from dotenv import load_dotenv
from mcp.server.mcpserver.exceptions import ToolError

TOKEN_URL = "https://id.twitch.tv/oauth2/token"
BASE_URL = "https://api.twitch.tv/helix/"

# Used when running from this folder. With Claude Desktop the values come from its settings.
load_dotenv(Path(__file__).resolve().parent.parent / ".env", encoding="utf-8-sig")

# Kept in memory only. Nothing about the token or the answers is written to disk.
token_state = {"value": None, "expires_at": 0.0}
limit_state = {"limit": None, "remaining": None, "reset_at": None}

LOGIN_HELP = (
    "Twitch did not accept the Client ID or Client Secret. "
    "Check both in the connector settings. If the secret was lost, make a new one in the Twitch developer console."
)


def read_setting(name):
    value = os.getenv(name, "").strip()
    if not value:
        raise ToolError(f"{name} is missing. Add it to the connector settings.")
    return value


def fetch_token():
    """Ask Twitch for an app access token. It works for public data and lasts about two months."""
    data = {
        "client_id": read_setting("TWITCH_CLIENT_ID"),
        "client_secret": read_setting("TWITCH_CLIENT_SECRET"),
        "grant_type": "client_credentials",
    }
    try:
        response = httpx.post(TOKEN_URL, data=data, timeout=30)
    except httpx.HTTPError:
        raise ToolError("Could not reach Twitch. Check your internet connection.")
    if response.status_code in (400, 401, 403):
        raise ToolError(LOGIN_HELP)
    if response.status_code != 200:
        raise ToolError(f"Twitch login failed with HTTP {response.status_code}. Try again in a minute.")
    body = response.json()
    token_state["value"] = body["access_token"]
    token_state["expires_at"] = time.time() + int(body.get("expires_in", 3600)) - 120
    return token_state["value"]


def get_token(force=False):
    if force or not token_state["value"] or time.time() >= token_state["expires_at"]:
        return fetch_token()
    return token_state["value"]


def clean_params(params):
    """Drop empty values. Lists are kept, because Twitch wants repeated names such as login=a&login=b."""
    cleaned = {}
    for name, value in params.items():
        if value in (None, "", []):
            continue
        cleaned[name] = value
    return cleaned


def remember_limits(headers):
    for key, name in (("limit", "ratelimit-limit"), ("remaining", "ratelimit-remaining"), ("reset_at", "ratelimit-reset")):
        raw = headers.get(name)
        if raw and raw.isdigit():
            limit_state[key] = int(raw)


def send(endpoint, params, token):
    headers = {
        "Authorization": "Bearer " + token,
        "Client-Id": read_setting("TWITCH_CLIENT_ID"),
        "Accept": "application/json",
    }
    try:
        return httpx.get(BASE_URL + endpoint, params=clean_params(params), headers=headers, timeout=30)
    except httpx.HTTPError:
        raise ToolError("Could not reach Twitch. Check your internet connection.")


def explain_error(response):
    try:
        message = str(response.json().get("message", ""))
    except ValueError:
        message = ""
    code = response.status_code
    if code == 429:
        return "Too many requests to Twitch. Wait a minute and try again."
    if code == 404:
        return message or "Not found."
    if code in (401, 403):
        return "Twitch refused this request. It may need a user login, which this connector does not use. " + message
    if code == 400:
        return "Twitch did not accept the request: " + (message or "bad request")
    return f"Twitch returned HTTP {code}. Try again in a minute."


def call_twitch(endpoint, params=None, allow_not_found=False):
    """Send one read request and return Twitch's JSON. A new token is fetched once if the old one stopped working."""
    params = params or {}
    response = send(endpoint, params, get_token())
    if response.status_code == 401:
        response = send(endpoint, params, get_token(force=True))
    remember_limits(response.headers)
    if response.status_code == 404 and allow_not_found:
        return None
    if response.status_code != 200:
        raise ToolError(explain_error(response))
    return response.json()


def get_rate_limit_report():
    return {
        "requests_allowed_per_minute": limit_state["limit"] or 800,
        "requests_left_in_this_minute_at_last_call": limit_state["remaining"],
        "note": "Twitch allows 800 requests a minute per Client ID. This shows what Twitch reported at the last call.",
    }
