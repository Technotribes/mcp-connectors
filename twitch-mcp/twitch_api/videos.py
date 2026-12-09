"""Past broadcasts, highlights and uploads. Only the information is given, never the video."""
from mcp.server.mcpserver.exceptions import ToolError

from twitch_api.client import call_twitch
from twitch_api.formatting import check_count, fill_size, trim_text
from twitch_api.users import resolve_one

TYPES = ["all", "archive", "highlight", "upload"]
SORTS = ["time", "trending", "views"]
PERIODS = ["all", "day", "week", "month"]


def tidy_video(item):
    return {
        "id": item.get("id"),
        "title": item.get("title"),
        "channel": item.get("user_name"),
        "channel_login": item.get("user_login"),
        "type": item.get("type"),
        "description": trim_text(item.get("description"), 300),
        "created_at": item.get("created_at"),
        "published_at": item.get("published_at"),
        "duration": item.get("duration"),
        "view_count": item.get("view_count"),
        "language": item.get("language"),
        "thumbnail_url": fill_size(item.get("thumbnail_url"), 320, 180),
        "link": item.get("url"),
    }


def get_videos(channel, game_id, video_ids, video_type, sort, period, language, first, cursor):
    if video_type not in TYPES:
        raise ToolError(f"video_type must be one of: {', '.join(TYPES)}")
    if sort not in SORTS:
        raise ToolError(f"sort must be one of: {', '.join(SORTS)}")
    if period not in PERIODS:
        raise ToolError(f"period must be one of: {', '.join(PERIODS)}")
    check_count(first)
    chosen = [bool(channel.strip()), bool(game_id.strip()), bool(video_ids)]
    if sum(chosen) != 1:
        raise ToolError("Give exactly one of: channel, game_id or video_ids.")
    if video_ids:
        if len(video_ids) > 100:
            raise ToolError("Give at most 100 video ids.")
        params = {"id": [item.strip() for item in video_ids]}
    else:
        params = {"type": video_type, "sort": sort, "period": period, "language": language.strip().lower(),
                  "first": first, "after": cursor.strip()}
        if channel.strip():
            params["user_id"] = resolve_one(channel)
        else:
            params["game_id"] = game_id.strip()
    data = call_twitch("videos", params)
    return {"videos": [tidy_video(item) for item in data.get("data", [])], "next_cursor": data.get("pagination", {}).get("cursor")}
