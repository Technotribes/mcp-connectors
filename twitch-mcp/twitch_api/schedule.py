"""A channel's planned streams."""
from twitch_api.client import call_twitch
from twitch_api.formatting import check_count, to_rfc_start
from twitch_api.users import resolve_one


def get_channel_schedule(channel, start_from, first, cursor):
    check_count(first, highest=25)
    broadcaster_id = resolve_one(channel)
    params = {"broadcaster_id": broadcaster_id, "first": first, "after": cursor.strip(), "start_time": to_rfc_start(start_from)}
    data = call_twitch("schedule", params, allow_not_found=True)
    if data is None:
        return {"segments": [], "note": "This channel has no schedule."}
    body = data.get("data", {})
    segments = []
    for item in body.get("segments") or []:
        category = item.get("category") or {}
        segments.append({
            "title": item.get("title"),
            "start_time": item.get("start_time"),
            "end_time": item.get("end_time"),
            "game": category.get("name"),
            "game_id": category.get("id"),
            "is_recurring": item.get("is_recurring"),
            "canceled_until": item.get("canceled_until"),
        })
    return {
        "channel": body.get("broadcaster_name"),
        "segments": segments,
        "vacation": body.get("vacation"),
        "next_cursor": data.get("pagination", {}).get("cursor"),
    }
