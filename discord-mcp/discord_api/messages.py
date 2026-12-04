from mcp.server.mcpserver.exceptions import ToolError

from discord_api.client import (
    get_from_discord,
    patch_to_discord,
    post_file_to_discord,
    post_to_discord,
    put_to_discord,
)


def check_content(content):
    # clear errors before Discord is called
    if not content.strip():
        raise ToolError("Message is empty.")

    if len(content) > 2000:
        raise ToolError("Message is too long. The limit is 2000 characters.")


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

        # images and files posted with the message
        attachments = []
        for attachment in message.get("attachments", []):
            attachment_info = {
                "id": attachment["id"],
                "file_name": attachment["filename"],
                "type": attachment.get("content_type"),
                "url": attachment["url"],
            }
            attachments.append(attachment_info)

        if attachments:
            message_info["attachments"] = attachments

        result.append(message_info)

    return result


def send_message(channel_id, content):
    check_content(content)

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
    check_content(content)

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


def search_messages(channel_id, text):
    # looks only through the latest 100 messages of the channel
    recent_messages = read_messages(channel_id, 100)
    search_text = text.lower()
    matches = []

    for message in recent_messages:
        content = message["content"].lower()
        if search_text in content:
            matches.append(message)

    return matches


def edit_message(channel_id, message_id, content):
    check_content(content)

    # Discord only lets the bot edit messages it sent itself
    body = {"content": content, "allowed_mentions": {"parse": []}}
    message = patch_to_discord(f"/channels/{channel_id}/messages/{message_id}", body)

    return {"id": message["id"], "content": message["content"]}


def pin_message(channel_id, message_id):
    put_to_discord(f"/channels/{channel_id}/messages/pins/{message_id}")

    return {"pinned": True, "message_id": message_id}


def send_text_file(channel_id, file_name, text):
    # the file is made from the given text, nothing is read from the computer
    files = {"files[0]": (file_name, text.encode("utf-8"), "text/plain")}
    message = post_file_to_discord(f"/channels/{channel_id}/messages", None, files)

    return {"id": message["id"], "file_name": file_name}
