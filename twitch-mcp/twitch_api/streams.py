"""Who is live on Twitch right now."""
from mcp.server.mcpserver.exceptions import ToolError

from twitch_api.client import call_twitch
from twitch_api.formatting import channel_link, check_count, fill_size, read_login

STREAM_TYPES = ["live", "all"]


def tidy_stream(item):
    return {
        "user_id": item.get("user_id"),
        "login": item.get("user_login"),
        "name": item.get("user_name"),
        "title": item.get("title"),
        "game_id": item.get("game_id"),
        "game": item.get("game_name"),
        "viewer_count": item.get("viewer_count"),
        "started_at": item.get("started_at"),
        "language": item.get("language"),
        "tags": item.get("tags") or [],
        "is_mature": item.get("is_mature"),
        "thumbnail_url": fill_size(item.get("thumbnail_url"), 440, 248),
        "link": channel_link(item.get("user_login")),
    }


def get_streams(channels, game_ids, language, stream_type, first, cursor):
    if stream_type not in STREAM_TYPES:
        raise ToolError("stream_type must be live or all.")
    check_count(first)
    if len(channels) > 100 or len(game_ids) > 100:
        raise ToolError("Give at most 100 channels or 100 game ids.")
    logins = [read_login(item) for item in channels]
    params = {
        "user_login": logins,
        "game_id": [item.strip() for item in game_ids],
        "language": language.strip().lower(),
        "type": stream_type,
        "first": first,
        "after": cursor.strip(),
    }
    data = call_twitch("streams", params)
    streams = [tidy_stream(item) for item in data.get("data", [])]
    result = {"streams": streams, "next_cursor": data.get("pagination", {}).get("cursor")}
    if logins:
        live = {stream["login"] for stream in streams}
        result["not_live"] = [login for login in logins if login not in live]
    return result
