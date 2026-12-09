"""Emotes, badges, cheermotes and chat settings of a channel. Chat messages themselves are not read."""
from twitch_api.client import call_twitch
from twitch_api.users import resolve_one


def tidy_emote(item):
    images = item.get("images", {})
    return {
        "id": item.get("id"),
        "name": item.get("name"),
        "type": item.get("emote_type"),
        "tier": item.get("tier") or None,
        "image_url": images.get("url_2x") or images.get("url_1x"),
    }


def cut_list(items, first, name):
    """Returns at most `first` items plus the total, so long lists do not flood the chat."""
    first = max(1, min(int(first), 500))
    result = {"total": len(items), "shown": min(first, len(items)), name: items[:first]}
    if len(items) > first:
        result["note"] = f"Showing the first {first} of {len(items)}. Raise first or use search to see more."
    return result


def get_global_emotes(first, search):
    data = call_twitch("chat/emotes/global")
    emotes = [tidy_emote(item) for item in data.get("data", [])]
    word = search.strip().lower()
    if word:
        emotes = [emote for emote in emotes if word in (emote.get("name") or "").lower()]
    return cut_list(emotes, first, "emotes")


def get_channel_emotes(channel):
    data = call_twitch("chat/emotes", {"broadcaster_id": resolve_one(channel)})
    return {"emotes": [tidy_emote(item) for item in data.get("data", [])]}


def get_chat_badges(channel, first):
    """With a channel: its own badges (such as subscriber badges). With no channel: the badges everyone has."""
    if channel.strip():
        data = call_twitch("chat/badges", {"broadcaster_id": resolve_one(channel)})
    else:
        data = call_twitch("chat/badges/global")
    badges = []
    for group in data.get("data", []):
        for version in group.get("versions", []):
            badges.append({
                "set": group.get("set_id"),
                "version": version.get("id"),
                "title": version.get("title"),
                "description": version.get("description"),
                "image_url": version.get("image_url_2x") or version.get("image_url_1x"),
            })
    return cut_list(badges, first, "badges")


def get_cheermotes(channel, first):
    params = {"broadcaster_id": resolve_one(channel)} if channel.strip() else {}
    data = call_twitch("bits/cheermotes", params)
    cheermotes = [{"prefix": item.get("prefix"), "type": item.get("type"),
                   "tiers": [tier.get("min_bits") for tier in item.get("tiers", [])]} for item in data.get("data", [])]
    return cut_list(cheermotes, first, "cheermotes")


def get_chat_settings(channel):
    data = call_twitch("chat/settings", {"broadcaster_id": resolve_one(channel)})
    items = data.get("data") or [{}]
    item = items[0]
    return {
        "slow_mode": item.get("slow_mode"),
        "slow_mode_wait_seconds": item.get("slow_mode_wait_time"),
        "followers_only_mode": item.get("follower_mode"),
        "followers_only_minutes": item.get("follower_mode_duration"),
        "subscribers_only_mode": item.get("subscriber_mode"),
        "emote_only_mode": item.get("emote_mode"),
        "unique_chat_mode": item.get("unique_chat_mode"),
    }
