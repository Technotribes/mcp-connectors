"""Tools for topics in a group. Off unless switched on."""

from typing import Literal

from telegram_api.groups import act
from tool_labels import DESTRUCTIVE, WRITE


def register(mcp):

    @mcp.tool(annotations=WRITE)
    def create_topic(chat_id: int | str, name: str) -> dict:
        """Create a topic. The result's message_thread_id is the topic id."""
        return act("createForumTopic", chat_id, {"name": name})

    @mcp.tool(annotations=WRITE)
    def edit_topic(chat_id: int | str, topic_id: int, name: str) -> dict:
        """Rename a topic."""
        return act("editForumTopic", chat_id, {"message_thread_id": topic_id, "name": name})

    @mcp.tool(annotations=WRITE)
    def close_topic(chat_id: int | str, topic_id: int) -> dict:
        """Close a topic so members cannot post in it."""
        return act("closeForumTopic", chat_id, {"message_thread_id": topic_id})

    @mcp.tool(annotations=WRITE)
    def reopen_topic(chat_id: int | str, topic_id: int) -> dict:
        """Reopen a closed topic."""
        return act("reopenForumTopic", chat_id, {"message_thread_id": topic_id})

    @mcp.tool(annotations=DESTRUCTIVE)
    def delete_topic(chat_id: int | str, topic_id: int) -> dict:
        """Delete a topic AND all its messages. This cannot be undone."""
        return act("deleteForumTopic", chat_id, {"message_thread_id": topic_id})

    @mcp.tool(annotations=DESTRUCTIVE)
    def unpin_topic_messages(chat_id: int | str, topic_id: int) -> dict:
        """Remove every pin inside one topic."""
        return act("unpinAllForumTopicMessages", chat_id, {"message_thread_id": topic_id})

    @mcp.tool(annotations=WRITE)
    def manage_general_topic(
        chat_id: int | str,
        action: Literal["rename", "close", "reopen", "hide", "unhide"],
        name: str | None = None,
    ) -> dict:
        """Rename, close, reopen, hide or unhide the General topic. name is for rename."""
        methods = {
            "rename": "editGeneralForumTopic",
            "close": "closeGeneralForumTopic",
            "reopen": "reopenGeneralForumTopic",
            "hide": "hideGeneralForumTopic",
            "unhide": "unhideGeneralForumTopic",
        }
        params = {"name": name} if action == "rename" else {}
        return act(methods[action], chat_id, params)
