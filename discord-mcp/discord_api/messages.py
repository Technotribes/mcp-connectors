from discord_api.client import get_from_discord, post_to_discord


def read_messages(channel_id, limit=20):
    # Discord allows 1 to 100 messages in one request
    limit = max(1, min(limit, 100))
    all_messages = get_from_discord(f"/channels/{channel_id}/messages?limit={limit}")
    result = []

    # Discord sends newest first, so reverse to read oldest first
    for message in reversed(all_messages):
        message_info = {
            "id": message["id"],
            "author": message["author"]["username"],
            "content": message["content"],
            "time": message["timestamp"],
        }
        result.append(message_info)

    return result


def send_message(channel_id, content):
    body = {
        "content": content,
        # stops the bot from pinging @everyone, roles or users
        "allowed_mentions": {"parse": []},
    }
    message = post_to_discord(f"/channels/{channel_id}/messages", body)

    return {
        "id": message["id"],
        "content": message["content"],
        "time": message["timestamp"],
    }


def reply_to_message(channel_id, message_id, content):
    body = {
        "content": content,
        "message_reference": {"message_id": message_id},
        # no pings, not even for the person being replied to
        "allowed_mentions": {"parse": [], "replied_user": False},
    }
    message = post_to_discord(f"/channels/{channel_id}/messages", body)

    return {
        "id": message["id"],
        "content": message["content"],
        "time": message["timestamp"],
    }
