from discord_api.client import get_from_discord, post_to_discord


def list_events(server_id):
    all_events = get_from_discord(f"/guilds/{server_id}/scheduled-events")
    result = []

    for event in all_events:
        location_info = event.get("entity_metadata") or {}
        event_info = {
            "id": event["id"],
            "name": event["name"],
            "description": event.get("description"),
            "start_time": event["scheduled_start_time"],
            "end_time": event.get("scheduled_end_time"),
            "location": location_info.get("location"),
        }
        result.append(event_info)

    return result


def create_event(server_id, name, start_time, end_time, location, description=""):
    body = {
        "name": name,
        "scheduled_start_time": start_time,
        "scheduled_end_time": end_time,
        "entity_metadata": {"location": location},
        # 3 means the event happens at a written location, not a voice channel
        "entity_type": 3,
        # 2 means only server members can see it (Discord's only choice)
        "privacy_level": 2,
    }

    if description:
        body["description"] = description

    event = post_to_discord(f"/guilds/{server_id}/scheduled-events", body)

    return {"id": event["id"], "name": event["name"]}
