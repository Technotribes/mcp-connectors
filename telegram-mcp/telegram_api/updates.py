"""Collects new messages from Telegram and saves them."""

import json

from telegram_api import store
from telegram_api.access import is_allowed
from telegram_api.client import call_telegram

UPDATE_TYPES = ["message", "edited_message", "channel_post", "edited_channel_post", "my_chat_member", "chat_join_request"]
FILE_KINDS = ["animation", "audio", "document", "video", "video_note", "voice", "sticker"]
OTHER_KINDS = ["poll", "location", "venue", "contact", "dice"]


def describe_event(message):
    """Explain group events, which have no text of their own."""
    if "group_chat_created" in message or "supergroup_chat_created" in message:
        return "Group created"
    if "new_chat_members" in message:
        names = ", ".join(member["first_name"] for member in message["new_chat_members"])
        return f"Joined the chat: {names}"
    if "left_chat_member" in message:
        return f"Left the chat: {message['left_chat_member']['first_name']}"
    if "new_chat_title" in message:
        return f"Chat title changed to: {message['new_chat_title']}"
    if "new_chat_photo" in message:
        return "Chat photo changed"
    if "delete_chat_photo" in message:
        return "Chat photo removed"
    if "pinned_message" in message:
        return f"Pinned message {message['pinned_message']['message_id']}"
    return None


def describe(message):
    """Turn Telegram's message into one flat row."""
    kind = "text" if "text" in message else "other"
    file = None

    if "photo" in message:
        kind = "photo"
        file = message["photo"][-1]  # the last one is the largest
    else:
        for name in FILE_KINDS:
            if name in message:
                kind = name
                file = message[name]
                break
        else:
            for name in OTHER_KINDS:
                if name in message:
                    kind = name

    text = message.get("text") or message.get("caption")
    if kind == "poll":
        text = message["poll"]["question"]

    event = describe_event(message)
    if event:
        kind = "event"
        text = event

    sender = message.get("from") or {}
    if "sender_chat" in message:
        sender_name = message["sender_chat"].get("title")
        sender_id = message["sender_chat"]["id"]
    else:
        sender_name = " ".join(filter(None, [sender.get("first_name"), sender.get("last_name")]))
        sender_id = sender.get("id")

    return {
        "chat_id": message["chat"]["id"],
        "message_id": message["message_id"],
        "date": message["date"],
        "sender_id": sender_id,
        "sender": sender_name,
        "kind": kind,
        "text": text,
        "file_id": file["file_id"] if file else None,
        "file_name": file.get("file_name") if file else None,
        "reply_to": (message.get("reply_to_message") or {}).get("message_id"),
    }


def describe_join_request(request):
    """A person asking to join. Kept until it is approved or declined."""
    person = request["from"]
    name = " ".join(filter(None, [person.get("first_name"), person.get("last_name")]))
    return (request["chat"]["id"], person["id"], name)


def collect_new_messages():
    """Fetch waiting updates, save them and return the new messages."""
    new_rows = []

    for _page in range(10):
        with store.open_database() as database:
            saved = database.execute("SELECT value FROM settings WHERE name = 'offset'").fetchone()

        params = {"limit": 100, "allowed_updates": json.dumps(UPDATE_TYPES)}
        if saved:
            params["offset"] = saved["value"]
        updates = call_telegram("getUpdates", params)
        if not updates:
            break

        with store.open_database() as database:
            for update in updates:
                for update_type in UPDATE_TYPES:
                    item = update.get(update_type)
                    if not item:
                        continue
                    chat = item["chat"]
                    if not is_allowed(chat["id"], chat.get("username")):
                        continue
                    store.save_chat(database, chat)
                    if update_type == "chat_join_request":
                        database.execute(
                            "INSERT OR REPLACE INTO join_requests VALUES (?, ?, ?)",
                            describe_join_request(item),
                        )
                    elif update_type != "my_chat_member":
                        row = describe(item)
                        store.save_message(database, row)
                        new_rows.append(row)
            database.execute(
                "INSERT OR REPLACE INTO settings VALUES ('offset', ?)",
                (updates[-1]["update_id"] + 1,),
            )

    return [store.readable(row) for row in new_rows] + store.pending_join_requests()
