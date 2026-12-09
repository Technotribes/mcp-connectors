"""Tools for sticker sets made by the bot. Off unless switched on."""

from typing import Literal

from telegram_api import stickers
from tool_labels import DESTRUCTIVE, READ_ONLY, WRITE


def register(mcp):

    @mcp.tool(annotations=READ_ONLY)
    def get_sticker_set(name: str) -> dict:
        """Show a sticker set: its title, type and every sticker with its id and emoji."""
        return stickers.get_set(name)

    @mcp.tool(annotations=WRITE)
    def create_sticker_set(
        user_id: int,
        name: str,
        title: str,
        source: str,
        emojis: list[str],
        sticker_type: Literal["regular", "custom_emoji"] = "regular",
        keywords: list[str] | None = None,
    ) -> dict:
        """Create a sticker set owned by a user (who must have started the bot) with one first sticker.

        source: a file in the files folder (.png or .webp 512x512, .tgs, .webm) or a Telegram file id.
        The bot username is added to the name automatically.
        """
        return stickers.create_set(user_id, name, title, source, emojis, sticker_type, keywords)

    @mcp.tool(annotations=WRITE)
    def add_sticker(
        user_id: int, name: str, source: str, emojis: list[str], keywords: list[str] | None = None
    ) -> dict:
        """Add a sticker to a set the bot created."""
        return stickers.add_sticker(user_id, name, source, emojis, keywords)

    @mcp.tool(annotations=DESTRUCTIVE)
    def replace_sticker(user_id: int, name: str, old_sticker_id: str, source: str, emojis: list[str]) -> dict:
        """Swap one sticker of a set for a new file, keeping its place."""
        return stickers.replace_sticker(user_id, name, old_sticker_id, source, emojis)

    @mcp.tool(annotations=DESTRUCTIVE)
    def delete_sticker(sticker_id: str) -> dict:
        """Remove one sticker from its set. sticker_id comes from get_sticker_set."""
        return stickers.delete_sticker(sticker_id)

    @mcp.tool(annotations=WRITE)
    def move_sticker(sticker_id: str, position: int) -> dict:
        """Move a sticker inside its set. Position 0 is the first."""
        return stickers.move_sticker(sticker_id, position)

    @mcp.tool(annotations=WRITE)
    def set_sticker_emojis(sticker_id: str, emojis: list[str]) -> dict:
        """Replace the emoji linked to a sticker (1 to 20)."""
        return stickers.set_emojis(sticker_id, emojis)

    @mcp.tool(annotations=WRITE)
    def set_sticker_keywords(sticker_id: str, keywords: list[str]) -> dict:
        """Replace the search keywords of a sticker (up to 20, 64 characters in total)."""
        return stickers.set_keywords(sticker_id, keywords)

    @mcp.tool(annotations=DESTRUCTIVE)
    def set_sticker_set_title(name: str, title: str) -> dict:
        """Rename a sticker set."""
        return stickers.set_title(name, title)

    @mcp.tool(annotations=DESTRUCTIVE)
    def set_sticker_set_thumbnail(user_id: int, name: str, source: str) -> dict:
        """Set the picture shown for a sticker set (a file in the files folder or a file id)."""
        return stickers.set_thumbnail(user_id, name, source)

    @mcp.tool(annotations=DESTRUCTIVE)
    def delete_sticker_set(name: str) -> dict:
        """Delete a whole sticker set the bot created. This cannot be undone."""
        return stickers.delete_set(name)
