from discord_api.client import get_from_discord, post_to_discord
from discord_api.messages import check_content


def list_forum_channels(server_id):
    all_channels = get_from_discord(f"/guilds/{server_id}/channels")
    result = []

    for channel in all_channels:
        # type 15 means a forum channel
        if channel["type"] == 15:
            result.append({"id": channel["id"], "name": channel["name"]})

    return result


def list_forum_posts(server_id, forum_id):
    # a forum post is a thread, this returns only the active ones
    data = get_from_discord(f"/guilds/{server_id}/threads/active")
    result = []

    for thread in data["threads"]:
        if thread["parent_id"] == forum_id:
            result.append({"id": thread["id"], "title": thread["name"]})

    return result


def create_forum_post(forum_id, title, content):
    check_content(content)

    body = {
        "name": title,
        "message": {"content": content, "allowed_mentions": {"parse": []}},
    }
    thread = post_to_discord(f"/channels/{forum_id}/threads", body)

    return {"id": thread["id"], "title": thread["name"]}
