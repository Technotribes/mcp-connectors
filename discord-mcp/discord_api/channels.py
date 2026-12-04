from discord_api.client import get_from_discord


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
