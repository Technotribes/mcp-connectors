"""Tools for group settings, invite links and members. Off unless switched on."""

from telegram_api import groups
from tool_labels import DESTRUCTIVE, WRITE


def register(mcp):

    @mcp.tool(annotations=DESTRUCTIVE)
    def set_chat_title(chat_id: int | str, title: str) -> dict:
        """Rename a group or channel."""
        return groups.set_title(chat_id, title)

    @mcp.tool(annotations=DESTRUCTIVE)
    def set_chat_description(chat_id: int | str, description: str) -> dict:
        """Replace the description of a group or channel. Empty text removes it."""
        return groups.set_description(chat_id, description)

    @mcp.tool(annotations=DESTRUCTIVE)
    def set_chat_photo(chat_id: int | str, file_name: str) -> dict:
        """Set the chat photo from a picture in the files folder."""
        return groups.set_photo(chat_id, file_name)

    @mcp.tool(annotations=DESTRUCTIVE)
    def delete_chat_photo(chat_id: int | str) -> dict:
        """Remove the chat photo."""
        return groups.act("deleteChatPhoto", chat_id)

    @mcp.tool(annotations=WRITE)
    def create_invite_link(
        chat_id: int | str,
        name: str | None = None,
        expire_hours: int | None = None,
        member_limit: int | None = None,
        needs_approval: bool = False,
    ) -> dict:
        """Create an invite link. Anyone with the link can use it, so share it with care."""
        return groups.create_link(chat_id, name, expire_hours, member_limit, needs_approval)

    @mcp.tool(annotations=DESTRUCTIVE)
    def edit_invite_link(
        chat_id: int | str,
        link: str,
        name: str | None = None,
        expire_hours: int | None = None,
        member_limit: int | None = None,
        needs_approval: bool = False,
    ) -> dict:
        """Change an invite link the bot created. Give all settings you want to keep."""
        return groups.edit_link(chat_id, link, name, expire_hours, member_limit, needs_approval)

    @mcp.tool(annotations=DESTRUCTIVE)
    def revoke_invite_link(chat_id: int | str, link: str) -> dict:
        """Permanently disable an invite link the bot created."""
        return groups.act("revokeChatInviteLink", chat_id, {"invite_link": link})

    @mcp.tool(annotations=WRITE)
    def approve_join_request(chat_id: int | str, user_id: int) -> dict:
        """Let a person who asked to join into the chat."""
        return groups.answer_join_request(chat_id, user_id, approve=True)

    @mcp.tool(annotations=DESTRUCTIVE)
    def decline_join_request(chat_id: int | str, user_id: int) -> dict:
        """Reject a request to join."""
        return groups.answer_join_request(chat_id, user_id, approve=False)

    @mcp.tool(annotations=WRITE)
    def set_member_tag(chat_id: int | str, user_id: int, tag: str) -> dict:
        """Set a short tag (up to 16 characters, no emoji) for a regular member. Empty removes it."""
        return groups.act("setChatMemberTag", chat_id, {"user_id": user_id, "tag": tag})

    @mcp.tool(annotations=WRITE)
    def set_admin_title(chat_id: int | str, user_id: int, title: str) -> dict:
        """Set the title of an admin the bot promoted (up to 16 characters, no emoji)."""
        params = {"user_id": user_id, "custom_title": title}
        return groups.act("setChatAdministratorCustomTitle", chat_id, params)

    @mcp.tool(annotations=DESTRUCTIVE)
    def set_group_sticker_set(chat_id: int | str, sticker_set_name: str) -> dict:
        """Choose the group's sticker set. Telegram allows this only in some large supergroups."""
        return groups.act("setChatStickerSet", chat_id, {"sticker_set_name": sticker_set_name})

    @mcp.tool(annotations=DESTRUCTIVE)
    def delete_group_sticker_set(chat_id: int | str) -> dict:
        """Remove the group's sticker set."""
        return groups.act("deleteChatStickerSet", chat_id)
