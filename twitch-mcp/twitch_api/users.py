"""Look up Twitch users and channels by name or ID."""
from mcp.server.mcpserver.exceptions import ToolError

from twitch_api.client import call_twitch
from twitch_api.formatting import channel_link, split_ids_and_logins, trim_text


def tidy_user(item):
    return {
        "id": item.get("id"),
        "login": item.get("login"),
        "display_name": item.get("display_name"),
        "type": item.get("type") or "regular",
        "broadcaster_type": item.get("broadcaster_type") or "none",
        "description": trim_text(item.get("description"), 500),
        "profile_image_url": item.get("profile_image_url"),
        "offline_image_url": item.get("offline_image_url"),
        "created_at": item.get("created_at"),
        "link": channel_link(item.get("login")),
    }


def get_users(users):
    if not 1 <= len(users) <= 100:
        raise ToolError("Give between 1 and 100 users.")
    ids, logins = split_ids_and_logins(users)
    data = call_twitch("users", {"id": ids, "login": logins})
    found = [tidy_user(item) for item in data.get("data", [])]
    have = {user["login"] for user in found} | {user["id"] for user in found}
    missing = [item for item in ids + logins if item not in have]
    return {"users": found, "not_found": missing}


def resolve_one(user):
    """Turn a channel name, link or ID into a user ID. One request if it is a name."""
    ids, logins = split_ids_and_logins([user])
    if ids:
        return ids[0]
    data = call_twitch("users", {"login": logins})
    items = data.get("data") or []
    if not items:
        raise ToolError(f"No Twitch channel found for '{user}'.")
    return items[0]["id"]


def resolve_many(users):
    """Turn a mixed list into user IDs. IDs given are kept; names are looked up in one request."""
    ids, logins = split_ids_and_logins(users)
    if logins:
        data = call_twitch("users", {"login": logins})
        ids += [item["id"] for item in data.get("data", [])]
    return ids
