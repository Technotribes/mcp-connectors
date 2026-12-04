from discord_api import moderation
from tool_labels import DESTRUCTIVE, WRITE


def register(mcp):

    @mcp.tool(annotations=DESTRUCTIVE)
    def delete_message(channel_id: str, message_id: str) -> dict:
        """Permanently delete a message. Cannot be undone. Only when the user clearly asks, and confirm which message first."""
        return moderation.delete_message(channel_id, message_id)

    @mcp.tool(annotations=DESTRUCTIVE)
    def delete_channel(channel_id: str) -> dict:
        """Permanently delete a channel and all its messages. Cannot be undone. Only when the user clearly asks, and confirm the channel name first."""
        return moderation.delete_channel(channel_id)

    @mcp.tool(annotations=DESTRUCTIVE)
    def timeout_member(server_id: str, user_id: str, minutes: int) -> dict:
        """Stop a member from posting for some minutes (0 removes the timeout). Only when the user clearly asks, and confirm who first."""
        return moderation.timeout_member(server_id, user_id, minutes)

    @mcp.tool(annotations=DESTRUCTIVE)
    def kick_member(server_id: str, user_id: str) -> dict:
        """Remove a member from the server. They can rejoin with an invite. Only when the user clearly asks, and confirm who first."""
        return moderation.kick_member(server_id, user_id)

    @mcp.tool(annotations=DESTRUCTIVE)
    def ban_member(server_id: str, user_id: str) -> dict:
        """Remove a member and block them from rejoining. Only when the user clearly asks, and confirm who first."""
        return moderation.ban_member(server_id, user_id)

    @mcp.tool(annotations=WRITE)
    def unban_member(server_id: str, user_id: str) -> dict:
        """Lift a ban so the user can join again. Only when the user asks."""
        return moderation.unban_member(server_id, user_id)
