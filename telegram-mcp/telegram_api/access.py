"""Optional list of chats the connector is allowed to use."""

import os

from mcp.server.mcpserver.exceptions import ToolError


def allowed_chats():
    """Chat ids or @usernames from TELEGRAM_ALLOWED_CHATS. Empty means every chat."""
    setting = os.getenv("TELEGRAM_ALLOWED_CHATS", "")
    return {item.strip().lower() for item in setting.split(",") if item.strip()}


def is_allowed(chat_id, username=None):
    allowed = allowed_chats()
    if not allowed:
        return True
    if str(chat_id).strip().lower() in allowed:
        return True
    return bool(username) and "@" + username.lower() in allowed


def check_chat(chat_id):
    if not is_allowed(chat_id):
        raise ToolError(f"Chat {chat_id} is not in TELEGRAM_ALLOWED_CHATS.")
