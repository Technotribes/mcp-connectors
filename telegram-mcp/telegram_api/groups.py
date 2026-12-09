"""Group settings, invite links, join requests, tags and sticker sets."""

import sqlite3
import time

from mcp.server.mcpserver.exceptions import ToolError

from telegram_api import files, store
from telegram_api.access import check_chat
from telegram_api.client import call_telegram


def act(method, chat_id, params=None, upload=None):
    """Run one action in an allowed chat."""
    check_chat(chat_id)
    result = call_telegram(method, {"chat_id": chat_id, **(params or {})}, files=upload)
    return {"done": True} if result is True else result


def answer_join_request(chat_id, user_id, approve):
    method = "approveChatJoinRequest" if approve else "declineChatJoinRequest"
    result = act(method, chat_id, {"user_id": user_id})
    try:
        store.remove_join_request(chat_id, user_id)
    except (sqlite3.Error, OSError):
        pass  # Telegram already did it
    return result


def set_title(chat_id, title):
    if not 1 <= len(title) <= 128:
        raise ToolError("The title needs 1 to 128 characters.")
    return act("setChatTitle", chat_id, {"title": title})


def set_description(chat_id, description):
    if len(description) > 255:
        raise ToolError("The description can have up to 255 characters.")
    return act("setChatDescription", chat_id, {"description": description})


def set_photo(chat_id, file_name):
    check_chat(chat_id)
    _text, path = files.find_source(file_name, "photo")
    if not path:
        raise ToolError("The chat photo must be a file in the files folder.")
    with path.open("rb") as handle:
        return act("setChatPhoto", chat_id, upload={"photo": (path.name, handle)})


def link_settings(name, expire_hours, member_limit, needs_approval):
    if member_limit and needs_approval:
        raise ToolError("Use member_limit or needs_approval, not both.")
    params = {}
    if name:
        params["name"] = name
    if expire_hours:
        params["expire_date"] = int(time.time() + expire_hours * 3600)
    if member_limit:
        params["member_limit"] = member_limit
    if needs_approval:
        params["creates_join_request"] = True
    return params


def create_link(chat_id, name=None, expire_hours=None, member_limit=None, needs_approval=False):
    params = link_settings(name, expire_hours, member_limit, needs_approval)
    return act("createChatInviteLink", chat_id, params)


def edit_link(chat_id, link, name=None, expire_hours=None, member_limit=None, needs_approval=False):
    params = link_settings(name, expire_hours, member_limit, needs_approval)
    return act("editChatInviteLink", chat_id, {"invite_link": link, **params})
