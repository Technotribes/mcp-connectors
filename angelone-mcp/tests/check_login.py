"""Checks that the four values in .env can log in to Angel One.

It prints only success or the error message. It never prints your PIN,
TOTP secret, API key or login token.
"""
import base64
import hashlib
import hmac
import os
import struct
import sys
import time
import uuid
from pathlib import Path

import httpx
from dotenv import load_dotenv

LOGIN_URL = "https://apiconnect.angelone.in/rest/auth/angelbroking/user/v1/loginByPassword"
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"
NAMES = ["ANGEL_CLIENT_ID", "ANGEL_PIN", "ANGEL_TOTP_SECRET", "ANGEL_API_KEY"]


def read_settings():
    """Read the four values from .env and stop if any is missing."""
    load_dotenv(ENV_FILE, encoding="utf-8-sig")
    settings = {}
    for name in NAMES:
        value = os.getenv(name, "").strip()
        if not value:
            sys.exit(f"Missing value in .env: {name}")
        settings[name] = value
    return settings


def make_totp(secret):
    """Make the same 6-digit code that Google Authenticator shows."""
    secret = secret.replace(" ", "").upper()
    padding = "=" * (-len(secret) % 8)
    try:
        key = base64.b32decode(secret + padding)
    except ValueError:
        sys.exit("ANGEL_TOTP_SECRET is not valid. Use the long text, not the 6-digit code.")
    step = struct.pack(">Q", int(time.time()) // 30)
    digest = hmac.new(key, step, hashlib.sha1).digest()
    start = digest[-1] & 0x0F
    number = struct.unpack(">I", digest[start:start + 4])[0] & 0x7FFFFFFF
    return f"{number % 1_000_000:06d}"


def make_headers(api_key):
    """Headers that Angel One asks for on every request."""
    public_ip = httpx.get("https://api.ipify.org", timeout=15).text.strip()
    mac = uuid.getnode()
    mac_text = ":".join(f"{(mac >> shift) & 0xFF:02x}" for shift in range(40, -1, -8))
    return {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "X-UserType": "USER",
        "X-SourceID": "WEB",
        "X-ClientLocalIP": "127.0.0.1",
        "X-ClientPublicIP": public_ip,
        "X-MACAddress": mac_text,
        "X-PrivateKey": api_key,
    }


def main():
    settings = read_settings()
    body = {
        "clientcode": settings["ANGEL_CLIENT_ID"],
        "password": settings["ANGEL_PIN"],
        "totp": make_totp(settings["ANGEL_TOTP_SECRET"]),
    }
    headers = make_headers(settings["ANGEL_API_KEY"])
    response = httpx.post(LOGIN_URL, json=body, headers=headers, timeout=30)

    try:
        result = response.json()
    except ValueError:
        sys.exit(f"Login failed. HTTP {response.status_code}, reply was not JSON.")

    if result.get("status") and result.get("data"):
        print("Login successful. All four values work.")
        return

    code = result.get("errorcode") or result.get("errorCode") or ""
    sys.exit(f"Login failed: {result.get('message')} {code}")


if __name__ == "__main__":
    main()
