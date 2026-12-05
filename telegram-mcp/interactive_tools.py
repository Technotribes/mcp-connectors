"""Tools for polls, locations, venues, contacts and dice."""

from telegram_api import interactive
from tool_labels import WRITE


def register(mcp):

    @mcp.tool(annotations=WRITE)
    def send_poll(
        chat_id: int | str,
        question: str,
        options: list[str],
        anonymous: bool = True,
        multiple_answers: bool = False,
        correct_options: list[int] | None = None,
        explanation: str | None = None,
        open_seconds: int | None = None,
        topic_id: int | None = None,
    ) -> dict:
        """Send a poll with up to 12 options.

        Give correct_options (option numbers starting at 1) to make it a quiz;
        explanation is then shown to voters. open_seconds closes the poll automatically.
        """
        return interactive.send_poll(chat_id, question, options, anonymous, multiple_answers,
                                     correct_options, explanation, open_seconds, topic_id)

    @mcp.tool(annotations=WRITE)
    def stop_poll(chat_id: int | str, message_id: int) -> dict:
        """Close a poll the bot sent and get the final vote counts. It cannot be reopened."""
        return interactive.stop_poll(chat_id, message_id)

    @mcp.tool(annotations=WRITE)
    def send_location(
        chat_id: int | str,
        latitude: float,
        longitude: float,
        live_seconds: int | None = None,
        topic_id: int | None = None,
    ) -> dict:
        """Send a map location. live_seconds (60 to 86400) makes it a live location."""
        return interactive.send_location(chat_id, latitude, longitude, live_seconds, topic_id)

    @mcp.tool(annotations=WRITE)
    def update_live_location(chat_id: int | str, message_id: int, latitude: float, longitude: float) -> dict:
        """Move a live location the bot sent."""
        return interactive.update_live_location(chat_id, message_id, latitude, longitude)

    @mcp.tool(annotations=WRITE)
    def stop_live_location(chat_id: int | str, message_id: int) -> dict:
        """Stop updating a live location the bot sent."""
        return interactive.stop_live_location(chat_id, message_id)

    @mcp.tool(annotations=WRITE)
    def send_venue(
        chat_id: int | str,
        latitude: float,
        longitude: float,
        title: str,
        address: str,
        topic_id: int | None = None,
    ) -> dict:
        """Send a named place with its address and map pin."""
        return interactive.send_venue(chat_id, latitude, longitude, title, address, topic_id)

    @mcp.tool(annotations=WRITE)
    def send_contact(
        chat_id: int | str,
        phone_number: str,
        first_name: str,
        last_name: str | None = None,
        topic_id: int | None = None,
    ) -> dict:
        """Share a contact card. Only use a number the user gave for this purpose."""
        return interactive.send_contact(chat_id, phone_number, first_name, last_name, topic_id)

    @mcp.tool(annotations=WRITE)
    def send_dice(chat_id: int | str, emoji: str = "🎲", topic_id: int | None = None) -> dict:
        """Send an animated dice with a random result.

        emoji: dice, darts, bowling, basketball, football or slot machine emoji.
        """
        return interactive.send_dice(chat_id, emoji, topic_id)
