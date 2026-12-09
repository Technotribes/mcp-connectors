"""Tools for the bot's own profile. Off unless switched on."""

from telegram_api import profile
from tool_labels import DESTRUCTIVE, READ_ONLY, WRITE


def register(mcp):

    @mcp.tool(annotations=READ_ONLY)
    def get_bot_profile(language_code: str | None = None) -> dict:
        """Show the bot's name, descriptions and command list."""
        return profile.get_profile(language_code)

    @mcp.tool(annotations=DESTRUCTIVE)
    def set_bot_name(name: str, language_code: str | None = None) -> dict:
        """Change the name people see for the bot (up to 64 characters). Telegram limits how often."""
        return profile.set_name(name, language_code)

    @mcp.tool(annotations=DESTRUCTIVE)
    def set_bot_description(description: str, language_code: str | None = None) -> dict:
        """Change the text shown when someone opens an empty chat with the bot (up to 512 characters)."""
        return profile.set_description(description, language_code)

    @mcp.tool(annotations=DESTRUCTIVE)
    def set_bot_short_description(short_description: str, language_code: str | None = None) -> dict:
        """Change the short text on the bot's profile page (up to 120 characters)."""
        return profile.set_short_description(short_description, language_code)

    @mcp.tool(annotations=DESTRUCTIVE)
    def set_bot_commands(commands: list[dict], language_code: str | None = None) -> dict:
        """Replace the bot's command menu. This does not make the bot answer them.

        commands example: [{"command": "help", "description": "Show help"}]
        """
        return profile.set_commands(commands, language_code)

    @mcp.tool(annotations=DESTRUCTIVE)
    def delete_bot_commands(language_code: str | None = None) -> dict:
        """Remove the bot's command menu."""
        return profile.delete_commands(language_code)

    @mcp.tool(annotations=DESTRUCTIVE)
    def set_bot_photo(file_name: str) -> dict:
        """Set the bot's profile photo from a JPG in the files folder."""
        return profile.set_photo(file_name)

    @mcp.tool(annotations=DESTRUCTIVE)
    def remove_bot_photo() -> dict:
        """Remove the bot's profile photo."""
        return profile.remove_photo()

    @mcp.tool(annotations=WRITE)
    def set_default_admin_rights(rights: list[str], for_channels: bool = False) -> dict:
        """Set the admin rights Telegram suggests when someone adds the bot as admin.

        Rights: manage_chat, delete_messages, manage_video_chats, restrict_members, change_info,
        invite_users, pin_messages, manage_topics, manage_tags, post_messages, edit_messages.
        An empty list clears the suggestion. It is only a suggestion; the person adding the bot can change it.
        """
        return profile.set_default_admin_rights(rights, for_channels)
