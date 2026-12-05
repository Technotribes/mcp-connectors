"""Sending, replying, forwarding and copying messages."""

import json
import sqlite3

from mcp.server.mcpserver.exceptions import ToolError

from telegram_api import store
from telegram_api.access import check_chat
from telegram_api.client import call_telegram
from telegram_api.updates import describe

MAX_TEXT = 4096


def remember(message):
    """Save what the bot sent, so the saved history shows both sides."""
    try:
        with store.open_database() as database:
            store.save_chat(database, message["chat"])
            store.save_message(database, describe(message))
    except (sqlite3.Error, OSError):
        pass  # the message is already sent, so never report this as a failure


def send_text(chat_id, text, formatting=None, silent=False, topic_id=None,
              reply_to=None, buttons=None):
    check_chat(chat_id)
    if not text.strip():
        raise ToolError("The message is empty.")
    if len(text) > MAX_TEXT:
        raise ToolError(f"The message has {len(text)} characters. The limit is {MAX_TEXT}.")

    params = {"chat_id": chat_id, "text": text}
    if formatting:
        params["parse_mode"] = formatting
    if silent:
        params["disable_notification"] = True
    if topic_id:
        params["message_thread_id"] = topic_id
    if reply_to:
        params["reply_parameters"] = json.dumps({"message_id": reply_to})
    if buttons:
        params["reply_markup"] = json.dumps({"inline_keyboard": buttons})

    message = call_telegram("sendMessage", params)
    remember(message)
    return {"sent": True, "chat_id": message["chat"]["id"], "message_id": message["message_id"]}


def post_message(method, chat_id, params, topic_id=None, files=None):
    """Send or change one message and save the result."""
    check_chat(chat_id)
    params = {"chat_id": chat_id, **params}
    if topic_id:
        params["message_thread_id"] = topic_id
    message = call_telegram(method, params, files=files)
    remember(message)
    return {"done": True, "chat_id": message["chat"]["id"], "message_id": message["message_id"]}


def link_buttons(links):
    """Turn [{"text": ..., "url": ...}] into one button per row."""
    if not links:
        raise ToolError("Give at least one button.")
    rows = []
    for link in links:
        if not link.get("text") or not link.get("url"):
            raise ToolError('Each button needs "text" and "url".')
        rows.append([{"text": link["text"], "url": link["url"]}])
    return rows


def move_messages(method, from_chat_id, to_chat_id, message_ids):
    """method is forwardMessages or copyMessages."""
    check_chat(from_chat_id)
    check_chat(to_chat_id)
    if not 1 <= len(message_ids) <= 100:
        raise ToolError("Give between 1 and 100 message ids.")

    params = {
        "chat_id": to_chat_id,
        "from_chat_id": from_chat_id,
        "message_ids": json.dumps(sorted(set(message_ids))),
    }
    result = call_telegram(method, params)
    return {"new_message_ids": [item["message_id"] for item in result]}


def show_typing(chat_id):
    check_chat(chat_id)
    call_telegram("sendChatAction", {"chat_id": chat_id, "action": "typing"})
    return {"shown": True}
