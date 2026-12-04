from discord_api.client import get_from_discord, patch_to_discord, post_to_discord


def list_channels(server_id):
    all_channels = get_from_discord(f"/guilds/{server_id}/channels")
    result = []

    for channel in all_channels:
        # type 0 means a normal text channel
        if channel["type"] == 0:
            channel_info = {
                "id": channel["id"],
                "name": channel["name"],
            }
            result.append(channel_info)

    return result


def create_channel(server_id, name, topic=""):
    # type 0 means a normal text channel
    body = {"name": name, "type": 0, "topic": topic}
    channel = post_to_discord(f"/guilds/{server_id}/channels", body)

    return {"id": channel["id"], "name": channel["name"]}


def edit_channel(channel_id, name=None, topic=None):
    body = {}

    # only send the values that should change
    if name is not None:
        body["name"] = name

    if topic is not None:
        body["topic"] = topic

    channel = patch_to_discord(f"/channels/{channel_id}", body)

    return {"id": channel["id"], "name": channel["name"], "topic": channel.get("topic")}
