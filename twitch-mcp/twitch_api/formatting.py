"""Small helpers that read names and links and tidy Twitch values."""
import re
from urllib.parse import urlparse

from mcp.server.mcpserver.exceptions import ToolError

LOGIN_PATTERN = re.compile(r"^[A-Za-z0-9_]{1,25}$")
NUMBER_PATTERN = re.compile(r"^\d{1,20}$")
# Words that follow twitch.tv/ in a link but are not channel names
NOT_CHANNELS = {"videos", "directory", "downloads", "jobs", "turbo", "settings", "p", "popout", "embed", "clip"}


def read_login(text):
    """Accept a channel name, @name or a twitch.tv link and return the lower-case login."""
    text = text.strip()
    if "twitch.tv" in text:
        link = urlparse(text if "://" in text else "https://" + text)
        parts = [part for part in link.path.split("/") if part]
        if parts and parts[0].lower() == "popout" and len(parts) > 1:
            parts = parts[1:]
        if parts and parts[0].lower() not in NOT_CHANNELS:
            text = parts[0]
    text = text.lstrip("@")
    if not LOGIN_PATTERN.match(text):
        raise ToolError(f"'{text}' is not a Twitch channel name or link.")
    return text.lower()


def split_ids_and_logins(items):
    """Sort a mixed list into numeric IDs and channel logins."""
    ids, logins = [], []
    for item in items:
        item = item.strip()
        if NUMBER_PATTERN.match(item):
            ids.append(item)
        else:
            logins.append(read_login(item))
    return ids, logins


def fill_size(template, width, height):
    """Twitch sends picture links with {width}x{height} in them."""
    if not template:
        return template
    return template.replace("{width}", str(width)).replace("{height}", str(height))


def trim_text(text, limit):
    text = text or ""
    if len(text) <= limit:
        return text
    return text[:limit].rstrip() + "..."


def channel_link(login):
    return f"https://www.twitch.tv/{login}" if login else None


def to_rfc_start(date_text):
    """Turn 2026-12-01 into the time format that Twitch wants."""
    date_text = date_text.strip()
    if not date_text:
        return ""
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", date_text):
        raise ToolError("Dates must look like 2026-12-01.")
    return date_text + "T00:00:00Z"


def check_count(value, name="first", highest=100):
    if not 1 <= value <= highest:
        raise ToolError(f"{name} must be between 1 and {highest}.")
