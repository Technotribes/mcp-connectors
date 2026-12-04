from mcp.server.mcpserver import Image

from discord_api import attachments, direct_messages, events, forums, invites, polls
from tool_labels import READ_ONLY, WRITE


def register(mcp):

    @mcp.tool(annotations=READ_ONLY, structured_output=False)
    def view_image(channel_id: str, message_id: str) -> Image:
        """Look at the image attached to a message. Get message_id from read_messages."""
        image_bytes, image_format = attachments.get_image(channel_id, message_id)
        return Image(data=image_bytes, format=image_format)

    @mcp.tool(annotations=READ_ONLY)
    def list_events(server_id: str) -> list[dict]:
        """List the scheduled events of a server."""
        return events.list_events(server_id)

    @mcp.tool(annotations=READ_ONLY)
    def list_forum_channels(server_id: str) -> list[dict]:
        """List the forum channels of a server."""
        return forums.list_forum_channels(server_id)

    @mcp.tool(annotations=READ_ONLY)
    def list_forum_posts(server_id: str, forum_id: str) -> list[dict]:
        """List the active posts of a forum channel. To read one, use read_messages with the post id as channel_id."""
        return forums.list_forum_posts(server_id, forum_id)

    @mcp.tool(annotations=WRITE)
    def create_forum_post(forum_id: str, title: str, content: str) -> dict:
        """Create a post in a forum channel. Other people can see it, so only post when the user asks."""
        return forums.create_forum_post(forum_id, title, content)

    @mcp.tool(annotations=WRITE)
    def create_poll(channel_id: str, question: str, answers: list[str], hours: int = 24, allow_multiple: bool = False) -> dict:
        """Create a poll with 2 to 10 answers. Other people can see it, so only create one when the user asks."""
        return polls.create_poll(channel_id, question, answers, hours, allow_multiple)


# These reach people outside a channel or invite new ones, so they sit with the manage tools
def register_manage(mcp):

    @mcp.tool(annotations=WRITE)
    def create_event(server_id: str, name: str, start_time: str, end_time: str, location: str, description: str = "") -> dict:
        """Create a server event. Times are ISO 8601 with offset, such as 2026-12-10T15:00:00+05:30. Only when the user asks."""
        return events.create_event(server_id, name, start_time, end_time, location, description)

    @mcp.tool(annotations=WRITE)
    def create_invite(channel_id: str, hours: int = 24, max_uses: int = 1) -> dict:
        """Create an invite link that expires. Anyone with the link can join, so only when the user asks."""
        return invites.create_invite(channel_id, hours, max_uses)

    @mcp.tool(annotations=WRITE)
    def send_direct_message(user_id: str, content: str) -> dict:
        """Send a private message to one member. Only when the user asks, and confirm who and what first. Never use it to message many people."""
        return direct_messages.send_direct_message(user_id, content)
