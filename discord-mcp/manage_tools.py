from discord_api import channels, roles
from tool_labels import DESTRUCTIVE, WRITE


# These tools change the server, so they are only added when switched on
def register(mcp):
    @mcp.tool(annotations=WRITE)
    def create_channel(server_id: str, name: str, topic: str = "") -> dict:
        """Create a text channel in a Discord server. Only create one when the user asks."""
        return channels.create_channel(server_id, name, topic)

    @mcp.tool(annotations=DESTRUCTIVE)
    def edit_channel(channel_id: str, name: str | None = None, topic: str | None = None) -> dict:
        """Rename a channel or change its topic. Only edit when the user asks."""
        return channels.edit_channel(channel_id, name, topic)

    @mcp.tool(annotations=WRITE)
    def add_role(server_id: str, user_id: str, role_id: str) -> dict:
        """Give a role to a member. Get ids from list_members and list_roles. Only do this when the user asks."""
        return roles.add_role(server_id, user_id, role_id)

    @mcp.tool(annotations=DESTRUCTIVE)
    def remove_role(server_id: str, user_id: str, role_id: str) -> dict:
        """Take a role away from a member. Only do this when the user asks."""
        return roles.remove_role(server_id, user_id, role_id)
