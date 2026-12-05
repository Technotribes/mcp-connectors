"""Editing the bot's messages, reactions and pins."""

import json

from mcp.server.mcpserver.exceptions import ToolError

from telegram_api import files
from telegram_api.access import check_chat
from telegram_api.client import call_telegram
from telegram_api.media import check_caption
from telegram_api.sending import MAX_TEXT, link_buttons, post_message


def add_buttons(params, buttons):
    if buttons:
        params["reply_markup"] = json.dumps({"inline_keyboard": link_buttons(buttons)})


def edit_text(chat_id, message_id, text, formatting=None, buttons=None):
    if not text.strip():
        raise ToolError("The message is empty.")
    if len(text) > MAX_TEXT:
        raise ToolError(f"The message has {len(text)} characters. The limit is {MAX_TEXT}.")
    params = {"message_id": message_id, "text": text}
    if formatting:
        params["parse_mode"] = formatting
    add_buttons(params, buttons)
    return post_message("editMessageText", chat_id, params)


def edit_caption(chat_id, message_id, caption, buttons=None):
    check_caption(caption)
    params = {"message_id": message_id, "caption": caption}
    add_buttons(params, buttons)
    return post_message("editMessageCaption", chat_id, params)


def edit_media(chat_id, message_id, media_type, source, caption=None):
    check_chat(chat_id)
    check_caption(caption)
    text, path = files.find_source(source, media_type)
    media = {"type": media_type, "media": "attach://new_file" if path else text}
    if caption:
        media["caption"] = caption
    params = {"message_id": message_id, "media": json.dumps(media)}
    if not path:
        return post_message("editMessageMedia", chat_id, params)
    with path.open("rb") as handle:
        return post_message("editMessageMedia", chat_id, params,
                            files={"new_file": (path.name, handle)})


def edit_buttons(chat_id, message_id, buttons):
    params = {"message_id": message_id}
    add_buttons(params, buttons)
    return post_message("editMessageReplyMarkup", chat_id, params)


def react(chat_id, message_id, emoji, big=False):
    check_chat(chat_id)
    reaction = [{"type": "emoji", "emoji": emoji}] if emoji else []
    params = {
        "chat_id": chat_id,
        "message_id": message_id,
        "reaction": json.dumps(reaction),
        "is_big": big,
    }
    call_telegram("setMessageReaction", params)
    return {"done": True}


def pin(chat_id, message_id, silent=False):
    check_chat(chat_id)
    params = {"chat_id": chat_id, "message_id": message_id, "disable_notification": silent}
    call_telegram("pinChatMessage", params)
    return {"pinned": True}


def unpin(chat_id, message_id):
    check_chat(chat_id)
    call_telegram("unpinChatMessage", {"chat_id": chat_id, "message_id": message_id})
    return {"unpinned": True}


def unpin_all(chat_id):
    check_chat(chat_id)
    call_telegram("unpinAllChatMessages", {"chat_id": chat_id})
    return {"unpinned_all": True}
