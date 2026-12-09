"""Checks that the key in .env works with YouTube.

It makes one small request (1 quota unit) and prints only success or the
error message. It never prints your API key.
"""
import os
import sys
from pathlib import Path

import httpx
from dotenv import load_dotenv

URL = "https://www.googleapis.com/youtube/v3/videos"
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"
# The first video ever uploaded to YouTube
TEST_VIDEO = "jNQXAC9IVRw"


def main():
    load_dotenv(ENV_FILE, encoding="utf-8-sig")
    key = os.getenv("YOUTUBE_API_KEY", "").strip()
    if not key:
        sys.exit("FAILED: YOUTUBE_API_KEY is empty. Fill it in the .env file.")

    headers = {"X-Goog-Api-Key": key}
    params = {"part": "snippet", "id": TEST_VIDEO}
    try:
        response = httpx.get(URL, params=params, headers=headers, timeout=30)
    except httpx.HTTPError:
        sys.exit("FAILED: could not reach YouTube. Check your internet connection.")

    if response.status_code != 200:
        try:
            message = response.json()["error"]["message"]
        except (ValueError, KeyError, TypeError):
            message = f"HTTP {response.status_code}"
        sys.exit("FAILED: " + message)

    items = response.json().get("items", [])
    title = items[0]["snippet"]["title"] if items else "(no video returned)"
    print("OK: the key works. Test video title:", title)


if __name__ == "__main__":
    main()
