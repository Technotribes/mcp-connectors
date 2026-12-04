from discord_api import messages
from tool_labels import DESTRUCTIVE, READ_ONLY, WRITE


def register(mcp):

    @mcp.tool(annotations=READ_ONLY)
    def search_messages(channel_id: str, text: str) -> list[dict]:
        """Find messages containing some text, within the latest 100 messages of a channel."""
        return messages.search_messages(channel_id, text)

    @mcp.tool(annotations=DESTRUCTIVE)
    def edit_message(channel_id: str, message_id: str, content: str) -> dict:
        """Change the text of a message the bot sent earlier. Only edit when the user asks."""
        return messages.edit_message(channel_id, message_id, content)

    @mcp.tool(annotations=WRITE)
    def pin_message(channel_id: str, message_id: str) -> dict:
        """Pin a message in a channel. Only pin when the user asks."""
        return messages.pin_message(channel_id, message_id)

    @mcp.tool(annotations=WRITE)
    def send_text_file(channel_id: str, file_name: str, text: str) -> dict:
        """Post a text file (such as notes.txt) made from the given text. Other people can see it, so only send when the user asks."""
        return messages.send_text_file(channel_id, file_name, text)
