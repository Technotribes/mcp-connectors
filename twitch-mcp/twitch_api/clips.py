"""Clips of a channel or a game. Only the information about a clip is given, never the video file."""
from mcp.server.mcpserver.exceptions import ToolError

from twitch_api.client import call_twitch
from twitch_api.formatting import check_count, to_rfc_start
from twitch_api.users import resolve_one


def tidy_clip(item):
    return {
        "id": item.get("id"),
        "title": item.get("title"),
        "channel": item.get("broadcaster_name"),
        "channel_id": item.get("broadcaster_id"),
        "clipped_by": item.get("creator_name"),
        "game_id": item.get("game_id"),
        "language": item.get("language"),
        "view_count": item.get("view_count"),
        "duration_seconds": item.get("duration"),
        "created_at": item.get("created_at"),
        "video_id": item.get("video_id") or None,
        "is_featured": item.get("is_featured"),
        "thumbnail_url": item.get("thumbnail_url"),
        "link": item.get("url"),
    }


def get_clips(channel, game_id, clip_ids, started_after, started_before, first, cursor):
    check_count(first)
    chosen = [bool(channel.strip()), bool(game_id.strip()), bool(clip_ids)]
    if sum(chosen) != 1:
        raise ToolError("Give exactly one of: channel, game_id or clip_ids.")
    params = {
        "first": first,
        "after": cursor.strip(),
        "started_at": to_rfc_start(started_after),
        "ended_at": to_rfc_start(started_before),
    }
    if channel.strip():
        params["broadcaster_id"] = resolve_one(channel)
    elif game_id.strip():
        params["game_id"] = game_id.strip()
    else:
        if len(clip_ids) > 100:
            raise ToolError("Give at most 100 clip ids.")
        params = {"id": [item.strip() for item in clip_ids]}
    data = call_twitch("clips", params)
    return {"clips": [tidy_clip(item) for item in data.get("data", [])], "next_cursor": data.get("pagination", {}).get("cursor")}
