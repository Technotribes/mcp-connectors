from discord_api.client import post_to_discord


def create_thread(channel_id, message_id, name):
    body = {"name": name}
    path = f"/channels/{channel_id}/messages/{message_id}/threads"
    thread = post_to_discord(path, body)

    return {"id": thread["id"], "name": thread["name"]}
