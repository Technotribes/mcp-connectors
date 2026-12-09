"""Tools that act against members or remove things. Off unless switched on."""

from telegram_api import moderation
from telegram_api.groups import act
from tool_labels import DESTRUCTIVE


def register(mcp):

    @mcp.tool(annotations=DESTRUCTIVE)
    def ban_member(
        chat_id: int | str, user_id: int, minutes: int | None = None, delete_their_messages: bool = False
    ) -> dict:
        """Remove a member and block them from returning. Without minutes the ban is permanent.

        Only do this when the user clearly asks and the person is certain.
        """
        return moderation.ban(chat_id, user_id, minutes, delete_their_messages)

    @mcp.tool(annotations=DESTRUCTIVE)
    def unban_member(chat_id: int | str, user_id: int) -> dict:
        """Lift a ban. The person is not added back; they need an invite link."""
        return moderation.unban(chat_id, user_id)

    @mcp.tool(annotations=DESTRUCTIVE)
    def restrict_member(
        chat_id: int | str, user_id: int, allowed: list[str], minutes: int | None = None
    ) -> dict:
        """Limit what one member can do. Everything not listed in allowed is blocked.

        An empty list mutes them. List every ability to lift the limits.
        Abilities: messages, photos, videos, video_notes, voice_notes, audios, documents,
        polls, other_messages, link_previews, reactions, change_info, invite_users,
        pin_messages, manage_topics, edit_tag.
        """
        return moderation.restrict(chat_id, user_id, allowed, minutes)

    @mcp.tool(annotations=DESTRUCTIVE)
    def promote_member(chat_id: int | str, user_id: int, rights: list[str]) -> dict:
        """Make a member an admin with exactly these rights. An empty list removes admin status.

        Rights: manage_chat, delete_messages, manage_video_chats, restrict_members, change_info,
        invite_users, pin_messages, manage_topics, manage_tags, post_messages, edit_messages.
        """
        return moderation.promote(chat_id, user_id, rights)

    @mcp.tool(annotations=DESTRUCTIVE)
    def set_chat_permissions(chat_id: int | str, allowed: list[str]) -> dict:
        """Set what ALL regular members can do. Everything not listed is blocked.

        Uses the same ability names as restrict_member.
        """
        return moderation.set_permissions(chat_id, allowed)

    @mcp.tool(annotations=DESTRUCTIVE)
    def delete_messages(chat_id: int, message_ids: list[int]) -> dict:
        """Permanently delete 1 to 100 messages for everyone."""
        return moderation.delete_messages(chat_id, message_ids)

    @mcp.tool(annotations=DESTRUCTIVE)
    def remove_reactions(chat_id: int | str, user_id: int, message_id: int | None = None) -> dict:
        """Remove a user's reaction from one message, or their recent reactions in the chat."""
        return moderation.remove_reactions(chat_id, user_id, message_id)

    @mcp.tool(annotations=DESTRUCTIVE)
    def ban_sender_chat(chat_id: int | str, sender_chat_id: int) -> dict:
        """Block a channel from posting as itself in this chat."""
        return act("banChatSenderChat", chat_id, {"sender_chat_id": sender_chat_id})

    @mcp.tool(annotations=DESTRUCTIVE)
    def unban_sender_chat(chat_id: int | str, sender_chat_id: int) -> dict:
        """Allow a blocked channel to post again."""
        return act("unbanChatSenderChat", chat_id, {"sender_chat_id": sender_chat_id})

    @mcp.tool(annotations=DESTRUCTIVE)
    def leave_chat(chat_id: int | str) -> dict:
        """Make the bot leave a chat. Someone must add it again to return."""
        return act("leaveChat", chat_id)
