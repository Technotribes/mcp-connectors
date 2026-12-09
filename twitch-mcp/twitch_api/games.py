"""Games and categories."""
from mcp.server.mcpserver.exceptions import ToolError

from twitch_api.client import call_twitch
from twitch_api.formatting import check_count, fill_size


def tidy_game(item):
    return {
        "id": item.get("id"),
        "name": item.get("name"),
        "box_art_url": fill_size(item.get("box_art_url"), 285, 380),
        "igdb_id": item.get("igdb_id") or None,
    }


def get_top_games(first, cursor):
    check_count(first)
    data = call_twitch("games/top", {"first": first, "after": cursor.strip()})
    return {"games": [tidy_game(item) for item in data.get("data", [])], "next_cursor": data.get("pagination", {}).get("cursor")}


def get_games(names, ids):
    if not names and not ids:
        raise ToolError("Give game names or game ids.")
    if len(names) + len(ids) > 100:
        raise ToolError("Give at most 100 games.")
    data = call_twitch("games", {"name": [item.strip() for item in names], "id": [item.strip() for item in ids]})
    return {"games": [tidy_game(item) for item in data.get("data", [])]}
