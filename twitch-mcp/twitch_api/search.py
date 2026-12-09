"""Search Twitch channels and categories."""
from mcp.server.mcpserver.exceptions import ToolError

from twitch_api.client import call_twitch
from twitch_api.formatting import channel_link, check_count, fill_size


def search_channels(query, live_only, first, cursor):
    if not query.strip():
        raise ToolError("Give a search text.")
    check_count(first)
    params = {"query": query.strip(), "live_only": "true" if live_only else "false", "first": first, "after": cursor.strip()}
    data = call_twitch("search/channels", params)
    channels = []
    for item in data.get("data", []):
        channels.append({
            "id": item.get("id"),
            "login": item.get("broadcaster_login"),
            "name": item.get("display_name"),
            "is_live": item.get("is_live"),
            "title": item.get("title"),
            "game_id": item.get("game_id"),
            "game": item.get("game_name"),
            "language": item.get("broadcaster_language"),
            "tags": item.get("tags") or [],
            "started_at": item.get("started_at") or None,
            "link": channel_link(item.get("broadcaster_login")),
        })
    return {"channels": channels, "next_cursor": data.get("pagination", {}).get("cursor")}


def search_categories(query, first, cursor):
    if not query.strip():
        raise ToolError("Give a search text.")
    check_count(first)
    data = call_twitch("search/categories", {"query": query.strip(), "first": first, "after": cursor.strip()})
    categories = [
        {"id": item.get("id"), "name": item.get("name"), "box_art_url": fill_size(item.get("box_art_url"), 285, 380)}
        for item in data.get("data", [])
    ]
    return {"categories": categories, "next_cursor": data.get("pagination", {}).get("cursor")}
