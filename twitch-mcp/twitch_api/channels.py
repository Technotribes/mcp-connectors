"""Channel settings that are public: title, game, language, tags."""
from mcp.server.mcpserver.exceptions import ToolError

from twitch_api.client import call_twitch
from twitch_api.formatting import channel_link
from twitch_api.users import resolve_many


def get_channel_info(channels):
    if not 1 <= len(channels) <= 100:
        raise ToolError("Give between 1 and 100 channels.")
    ids = resolve_many(channels)
    if not ids:
        return {"channels": [], "note": "No matching channels found."}
    data = call_twitch("channels", {"broadcaster_id": ids})
    items = []
    for item in data.get("data", []):
        items.append({
            "id": item.get("broadcaster_id"),
            "login": item.get("broadcaster_login"),
            "name": item.get("broadcaster_name"),
            "title": item.get("title"),
            "game_id": item.get("game_id"),
            "game": item.get("game_name"),
            "language": item.get("broadcaster_language"),
            "tags": item.get("tags") or [],
            "stream_delay_seconds": item.get("delay"),
            "is_branded_content": item.get("is_branded_content"),
            "content_labels": item.get("content_classification_labels") or [],
            "link": channel_link(item.get("broadcaster_login")),
        })
    return {"channels": items}


def get_content_labels():
    data = call_twitch("content_classification_labels", {"locale": "en-US"})
    return {"labels": [{"id": item.get("id"), "name": item.get("name"), "description": item.get("description")} for item in data.get("data", [])]}
