"""Small helpers that tidy YouTube values and read links."""
import html
import re
from urllib.parse import parse_qs, urlparse

from mcp.server.mcpserver.exceptions import ToolError

VIDEO_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{11}$")
CHANNEL_ID_PATTERN = re.compile(r"^UC[A-Za-z0-9_-]{22}$")
DURATION_PATTERN = re.compile(r"^P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?$")


def to_number(text):
    """YouTube sends counts as text. Turn them into numbers. A hidden count becomes None."""
    try:
        return int(text)
    except (TypeError, ValueError):
        return None


def readable_duration(iso_text):
    """Turn PT1H2M5S into 1:02:05."""
    match = DURATION_PATTERN.match(iso_text or "")
    if not match:
        return None
    days, hours, minutes, seconds = (int(part or 0) for part in match.groups())
    hours += days * 24
    if hours:
        return f"{hours}:{minutes:02d}:{seconds:02d}"
    return f"{minutes}:{seconds:02d}"


def video_link(video_id):
    return f"https://www.youtube.com/watch?v={video_id}"


def channel_link(channel_id):
    return f"https://www.youtube.com/channel/{channel_id}"


def trim_text(text, limit):
    text = html.unescape(text or "")
    if len(text) <= limit:
        return text
    return text[:limit].rstrip() + "..."


def split_link(text):
    """Split a web address into its host and path parts."""
    link = urlparse(text if "://" in text else "https://" + text)
    host = link.netloc.lower().removeprefix("www.").removeprefix("m.")
    parts = [part for part in link.path.split("/") if part]
    return host, parts, link.query


def read_video_id(text):
    """Accept a video ID or a YouTube link and return the video ID."""
    text = text.strip()
    if VIDEO_ID_PATTERN.match(text):
        return text
    host, parts, query = split_link(text)
    video_id = None
    if host == "youtu.be" and parts:
        video_id = parts[0]
    elif host.endswith("youtube.com"):
        if len(parts) > 1 and parts[0] in ("shorts", "embed", "live", "v"):
            video_id = parts[1]
        else:
            video_id = parse_qs(query).get("v", [None])[0]
    if video_id and VIDEO_ID_PATTERN.match(video_id):
        return video_id
    raise ToolError(f"'{text}' is not a YouTube video ID or link.")


def read_channel(text):
    """Work out what the user gave. Returns ("id", value) or ("handle", value)."""
    text = text.strip()
    if CHANNEL_ID_PATTERN.match(text):
        return "id", text
    if text.startswith("@"):
        return "handle", text
    if "://" in text or "youtube.com" in text:
        host, parts, query = split_link(text)
        if len(parts) > 1 and parts[0] == "channel" and CHANNEL_ID_PATTERN.match(parts[1]):
            return "id", parts[1]
        if parts and parts[0].startswith("@"):
            return "handle", parts[0]
        raise ToolError("Use a channel link that has a channel ID or an @handle in it.")
    if text:
        return "handle", "@" + text
    raise ToolError("Give a channel ID, an @handle or a channel link.")


def to_start_of_day(date_text):
    """Turn 2026-12-01 into the time format that YouTube wants."""
    date_text = date_text.strip()
    if not date_text:
        return ""
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", date_text):
        raise ToolError("Dates must look like 2026-12-01.")
    return date_text + "T00:00:00Z"


def clean_text(text):
    """YouTube sends titles from search and playlists with HTML codes such as &#39;. Turn them into plain text."""
    return html.unescape(text) if text else text
