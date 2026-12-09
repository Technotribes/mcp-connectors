"""Sends read requests to the YouTube Data API and counts the quota used."""
import os
from pathlib import Path

import httpx
from dotenv import load_dotenv
from mcp.server.mcpserver.exceptions import ToolError

BASE_URL = "https://www.googleapis.com/youtube/v3/"
DAILY_QUOTA = 10000

# Used when running from this folder. With Claude Desktop the value comes from its settings.
load_dotenv(Path(__file__).resolve().parent.parent / ".env", encoding="utf-8-sig")

# Kept in memory only. Counts the units used since the connector started.
quota = {"used": 0}

QUOTA_TEXT = (
    "The daily YouTube quota of this key is used up. It resets at midnight Pacific time "
    "(about 12:30 pm in India). Try again after that."
)
KEY_TEXT = "The YouTube API key is not valid. Check it in the connector settings."
NOT_ENABLED_TEXT = (
    "YouTube Data API v3 is not turned on for the Google Cloud project of this key. "
    "Turn it on, wait a minute, then try again."
)
BLOCKED_TEXT = (
    "This key is restricted and does not allow this request. In Google Cloud, edit the key: "
    "allow YouTube Data API v3 and remove website or IP limits."
)

# Google's reason codes and what to tell the user
ERROR_HELP = {
    "quotaExceeded": QUOTA_TEXT,
    "dailyLimitExceeded": QUOTA_TEXT,
    "rateLimitExceeded": "Too many requests too fast. Wait a minute and try again.",
    "keyInvalid": KEY_TEXT,
    "API_KEY_INVALID": KEY_TEXT,
    "accessNotConfigured": NOT_ENABLED_TEXT,
    "SERVICE_DISABLED": NOT_ENABLED_TEXT,
    "API_KEY_SERVICE_BLOCKED": BLOCKED_TEXT,
    "API_KEY_HTTP_REFERRER_BLOCKED": BLOCKED_TEXT,
    "API_KEY_IP_ADDRESS_BLOCKED": BLOCKED_TEXT,
    "ipRefererBlocked": BLOCKED_TEXT,
    "commentsDisabled": "Comments are turned off for this video.",
    "videoNotFound": "Video not found. It may be private or deleted.",
    "playlistNotFound": "Playlist not found. It may be private or deleted.",
    "channelNotFound": "Channel not found.",
    "subscriptionForbidden": "This channel keeps its subscriptions private.",
    "forbidden": "YouTube refused this request. The item may be private.",
}


def read_key():
    value = os.getenv("YOUTUBE_API_KEY", "").strip()
    if not value:
        raise ToolError("YOUTUBE_API_KEY is missing. Add it to the connector settings.")
    return value


def explain_error(response):
    """Turn a YouTube error reply into a short plain message."""
    try:
        error = response.json()["error"]
    except (ValueError, KeyError, TypeError):
        return f"YouTube returned HTTP {response.status_code}. Try again in a minute."
    codes = [item.get("reason", "") for item in error.get("errors", [])]
    codes += [item.get("reason", "") for item in error.get("details", []) if isinstance(item, dict)]
    for code, text in ERROR_HELP.items():
        if code in codes:
            return text
    message = str(error.get("message", ""))
    if "api key not valid" in message.lower():
        return KEY_TEXT
    return f"YouTube error: {message}"


def call_youtube(endpoint, params, cost=1):
    """Send one read request. cost is the quota units that YouTube charges for it."""
    clean = {name: value for name, value in params.items() if value not in (None, "")}
    # The key goes in a header, so it never appears in a web address
    headers = {"X-Goog-Api-Key": read_key(), "Accept": "application/json"}
    try:
        response = httpx.get(BASE_URL + endpoint, params=clean, headers=headers, timeout=30)
    except httpx.HTTPError:
        raise ToolError("Could not reach YouTube. Check your internet connection.")
    if response.status_code != 200:
        raise ToolError(explain_error(response))
    quota["used"] += cost
    return response.json()


def get_quota_report():
    return {
        "units_used_since_connector_started": quota["used"],
        "daily_quota_per_key": DAILY_QUOTA,
        "note": (
            "This is only an estimate of what this connector has used. "
            "Other apps that use the same key also count. "
            "The daily quota resets at midnight Pacific time."
        ),
    }
