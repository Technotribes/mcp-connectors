"""Banning, muting, admin rights and deleting."""

import json
import sqlite3
import time

from mcp.server.mcpserver.exceptions import ToolError

from telegram_api import store
from telegram_api.groups import act

ABILITIES = {
    "messages": "can_send_messages",
    "photos": "can_send_photos",
    "videos": "can_send_videos",
    "video_notes": "can_send_video_notes",
    "voice_notes": "can_send_voice_notes",
    "audios": "can_send_audios",
    "documents": "can_send_documents",
    "polls": "can_send_polls",
    "other_messages": "can_send_other_messages",
    "link_previews": "can_add_web_page_previews",
    "reactions": "can_react_to_messages",
    "edit_tag": "can_edit_tag",
    "change_info": "can_change_info",
    "invite_users": "can_invite_users",
    "pin_messages": "can_pin_messages",
    "manage_topics": "can_manage_topics",
}

# Adding new admins is left out on purpose.
ADMIN_RIGHTS = [
    "manage_chat", "delete_messages", "manage_video_chats", "restrict_members",
    "change_info", "invite_users", "pin_messages", "manage_topics", "manage_tags",
    "post_messages", "edit_messages",
]


def until(minutes):
    if not 1 <= minutes <= 527040:
        raise ToolError("minutes must be between 1 and 527040 (366 days).")
    return int(time.time() + minutes * 60)


def permissions(allowed):
    unknown = [name for name in allowed if name not in ABILITIES]
    if unknown:
        raise ToolError("Unknown ability: " + ", ".join(unknown) + ". Use: " + ", ".join(ABILITIES))
    return json.dumps({field: name in allowed for name, field in ABILITIES.items()})


def ban(chat_id, user_id, minutes=None, delete_their_messages=False):
    params = {"user_id": user_id, "revoke_messages": delete_their_messages}
    if minutes:
        params["until_date"] = until(minutes)
    return act("banChatMember", chat_id, params)


def unban(chat_id, user_id):
    # only_if_banned stops Telegram from removing someone who is still a member.
    return act("unbanChatMember", chat_id, {"user_id": user_id, "only_if_banned": True})


def restrict(chat_id, user_id, allowed, minutes=None):
    params = {
        "user_id": user_id,
        "permissions": permissions(allowed),
        "use_independent_chat_permissions": True,
    }
    if minutes:
        params["until_date"] = until(minutes)
    return act("restrictChatMember", chat_id, params)


def promote(chat_id, user_id, rights):
    unknown = [name for name in rights if name not in ADMIN_RIGHTS]
    if unknown:
        raise ToolError("Unknown right: " + ", ".join(unknown) + ". Use: " + ", ".join(ADMIN_RIGHTS))
    params = {"user_id": user_id}
    for name in ADMIN_RIGHTS:
        params[f"can_{name}"] = name in rights
    return act("promoteChatMember", chat_id, params)


def set_permissions(chat_id, allowed):
    params = {"permissions": permissions(allowed), "use_independent_chat_permissions": True}
    return act("setChatPermissions", chat_id, params)


def delete_messages(chat_id, message_ids):
    if not 1 <= len(message_ids) <= 100:
        raise ToolError("Give between 1 and 100 message ids.")
    result = act("deleteMessages", chat_id, {"message_ids": json.dumps(message_ids)})
    try:
        with store.open_database() as database:
            database.executemany(
                "DELETE FROM messages WHERE chat_id = ? AND message_id = ?",
                [(chat_id, message_id) for message_id in message_ids],
            )
    except (sqlite3.Error, OSError):
        pass  # already deleted on Telegram
    return result


def remove_reactions(chat_id, user_id, message_id=None):
    if message_id:
        return act("deleteMessageReaction", chat_id, {"message_id": message_id, "user_id": user_id})
    return act("deleteAllMessageReactions", chat_id, {"user_id": user_id})
