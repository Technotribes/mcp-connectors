"""Logs in to Angel One and sends read requests."""
import base64
import hashlib
import hmac
import os
import struct
import time
import uuid
from pathlib import Path

import httpx
from dotenv import load_dotenv
from mcp.server.mcpserver.exceptions import ToolError

BASE_URL = "https://apiconnect.angelone.in"
LOGIN_PATH = "/rest/auth/angelbroking/user/v1/loginByPassword"
TOKEN_ERRORS = {"AG8001", "AG8002", "AB1010", "AB8050", "AB8051"}

# Used when running from this folder. With Claude Desktop the values come from its config.
load_dotenv(Path(__file__).resolve().parent.parent / ".env", encoding="utf-8-sig")

# Kept in memory only, never written to a file
session = {"token": None, "public_ip": None, "login_error": None}


def read_setting(name):
    value = os.getenv(name, "").strip()
    if not value:
        raise ToolError(f"{name} is missing. Add it to the connector settings.")
    return value


def make_totp(secret):
    """Make the same 6-digit code that an authenticator app shows."""
    secret = secret.replace(" ", "").upper()
    padding = "=" * (-len(secret) % 8)
    try:
        key = base64.b32decode(secret + padding)
    except ValueError:
        raise ToolError("ANGEL_TOTP_SECRET is not valid. Use the long text, not the 6-digit code.")
    step = struct.pack(">Q", int(time.time()) // 30)
    digest = hmac.new(key, step, hashlib.sha1).digest()
    start = digest[-1] & 0x0F
    number = struct.unpack(">I", digest[start:start + 4])[0] & 0x7FFFFFFF
    return f"{number % 1_000_000:06d}"


def call_angel(method, path, headers, body=None):
    """Send one request and return Angel One's JSON reply."""
    try:
        response = httpx.request(method, BASE_URL + path, headers=headers, json=body, timeout=30)
    except httpx.HTTPError:
        raise ToolError("Could not reach Angel One. Check your internet connection.")
    try:
        return response.json()
    except ValueError:
        raise ToolError(f"Angel One returned HTTP {response.status_code}. Try again in a minute.")


def make_headers():
    """Headers that Angel One asks for on every request."""
    if not session["public_ip"]:
        try:
            session["public_ip"] = httpx.get("https://api.ipify.org", timeout=15).text.strip()
        except httpx.HTTPError:
            raise ToolError("Could not find your public IP. Check your internet connection.")
    mac = uuid.getnode()
    mac_text = ":".join(f"{(mac >> shift) & 0xFF:02x}" for shift in range(40, -1, -8))
    return {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "X-UserType": "USER",
        "X-SourceID": "WEB",
        "X-ClientLocalIP": "127.0.0.1",
        "X-ClientPublicIP": session["public_ip"],
        "X-MACAddress": mac_text,
        "X-PrivateKey": read_setting("ANGEL_API_KEY"),
    }


def login():
    """Log in once. After a refused login, do not try again, to avoid a blocked account."""
    if session["login_error"]:
        raise ToolError(session["login_error"])
    body = {
        "clientcode": read_setting("ANGEL_CLIENT_ID"),
        "password": read_setting("ANGEL_PIN"),
        "totp": make_totp(read_setting("ANGEL_TOTP_SECRET")),
    }
    result = call_angel("POST", LOGIN_PATH, make_headers(), body)
    if not (result.get("status") and result.get("data")):
        session["login_error"] = (
            f"Angel One login failed: {result.get('message')}. "
            "Fix the settings, then restart the connector."
        )
        raise ToolError(session["login_error"])
    session["token"] = result["data"]["jwtToken"]


def get_data(path, body=None):
    """Read data. Logs in first, and once more if the login has expired.

    Some read requests send a question in a body, so Angel One wants POST for them.
    """
    method = "POST" if body else "GET"
    for attempt in (1, 2):
        if not session["token"]:
            login()
        headers = make_headers()
        headers["Authorization"] = f"Bearer {session['token']}"
        result = call_angel(method, path, headers, body)

        code = result.get("errorcode") or result.get("errorCode") or ""
        if code in TOKEN_ERRORS and attempt == 1:
            session["token"] = None
            continue
        succeeded = result.get("status", result.get("success"))
        if not succeeded:
            raise ToolError(f"Angel One error: {result.get('message')} {code}".strip())
        return result.get("data")
