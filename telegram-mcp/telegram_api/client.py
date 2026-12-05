"""The one place that sends requests to Telegram."""

import logging
import os
from pathlib import Path

import httpx
from dotenv import load_dotenv
from mcp.server.mcpserver.exceptions import ToolError

API_ADDRESS = "https://api.telegram.org"

# The token is part of every request address, so keep addresses out of the logs.
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

env_file = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_file, encoding="utf-8-sig")


def read_token():
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise ToolError("TELEGRAM_BOT_TOKEN is not set. Add it to .env or the Claude config.")
    return token


def call_telegram(method, params=None, files=None):
    """Call one Bot API method and return its result."""
    token = read_token()
    url = f"{API_ADDRESS}/bot{token}/{method}"

    try:
        response = httpx.post(url, data=params, files=files, timeout=300 if files else 60)
        answer = response.json()
    except (httpx.HTTPError, ValueError):
        # "from None" hides the original error, which can contain the token.
        note = ""
        if method.startswith(("send", "forward", "copy")):
            note = " It may still have gone through, so check before sending again."
        raise ToolError(f"Could not reach Telegram ({method}).{note}") from None

    if answer.get("ok"):
        return answer["result"]

    reason = answer.get("description", "unknown error")
    wait_seconds = answer.get("parameters", {}).get("retry_after")
    if wait_seconds:
        reason = f"{reason}. Wait {wait_seconds} seconds before trying again."
    raise ToolError(f"Telegram refused {method}: {reason}")
