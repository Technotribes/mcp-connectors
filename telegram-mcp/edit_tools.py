"""Tools for editing messages, reacting and pinning."""

from typing import Literal

from telegram_api import editing
from tool_labels import DESTRUCTIVE, WRITE


def register(mcp):

    @mcp.tool(annotations=DESTRUCTIVE)
    def edit_message_text(
        chat_id: int | str,
        message_id: int,
        text: str,
        formatting: Literal["HTML", "MarkdownV2"] | None = None,
        buttons: list[dict] | None = None,
    ) -> dict:
        """Replace the text of a message the bot sent.

        Existing buttons are removed unless you pass them again.
        """
        return editing.edit_text(chat_id, message_id, text, formatting, buttons)

    @mcp.tool(annotations=DESTRUCTIVE)
    def edit_message_caption(
        chat_id: int | str, message_id: int, caption: str, buttons: list[dict] | None = None
    ) -> dict:
        """Replace the caption of a photo, video or file the bot sent. Empty text removes it."""
        return editing.edit_caption(chat_id, message_id, caption, buttons)

    @mcp.tool(annotations=DESTRUCTIVE)
    def edit_message_media(
        chat_id: int | str,
        message_id: int,
        media_type: Literal["photo", "video", "animation", "audio", "document"],
        source: str,
        caption: str | None = None,
    ) -> dict:
        """Swap the file in a message the bot sent. The old caption is replaced too.

        source: a file name in the files folder, a web link, or a Telegram file id.
        """
        return editing.edit_media(chat_id, message_id, media_type, source, caption)

    @mcp.tool(annotations=DESTRUCTIVE)
    def edit_message_buttons(chat_id: int | str, message_id: int, buttons: list[dict]) -> dict:
        """Replace the link buttons of a message the bot sent. An empty list removes them.

        buttons example: [{"text": "Open website", "url": "https://example.com"}]
        """
        return editing.edit_buttons(chat_id, message_id, buttons)

    @mcp.tool(annotations=WRITE)
    def react_to_message(chat_id: int | str, message_id: int, emoji: str, big: bool = False) -> dict:
        """React to a message with one emoji, such as a thumbs up, heart or fire.

        Pass an empty emoji to remove the bot's reaction.
        """
        return editing.react(chat_id, message_id, emoji, big)

    @mcp.tool(annotations=WRITE)
    def pin_message(chat_id: int | str, message_id: int, silent: bool = False) -> dict:
        """Pin a message. In groups the bot needs the Pin messages admin right."""
        return editing.pin(chat_id, message_id, silent)

    @mcp.tool(annotations=WRITE)
    def unpin_message(chat_id: int | str, message_id: int) -> dict:
        """Unpin one message."""
        return editing.unpin(chat_id, message_id)

    @mcp.tool(annotations=DESTRUCTIVE)
    def unpin_all_messages(chat_id: int | str) -> dict:
        """Remove every pinned message in a chat. This cannot be undone in one step."""
        return editing.unpin_all(chat_id)
