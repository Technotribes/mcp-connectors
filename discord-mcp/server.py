import sys

from mcp.server.mcpserver import MCPServer

from discord_api import channels, members, messages, servers

mcp = MCPServer("discord-connector")


@mcp.tool()
def list_servers() -> list[dict]:
    """List the Discord servers this bot has joined, with their IDs."""
    return servers.list_servers()


@mcp.tool()
def list_channels(server_id: str) -> list[dict]:
    """List the text channels in a Discord server. Get server_id from list_servers."""
    return channels.list_channels(server_id)


@mcp.tool()
def read_messages(channel_id: str, limit: int = 20) -> list[dict]:
    """Read recent messages from a Discord text channel. Get channel_id from list_channels."""
    return messages.read_messages(channel_id, limit)


@mcp.tool()
def send_message(channel_id: str, content: str) -> dict:
    """Post a message in a Discord text channel as the bot (max 2000 characters). Other people can see it, so only send when the user asks."""
    return messages.send_message(channel_id, content)


@mcp.tool()
def list_members(server_id: str, limit: int = 50) -> list[dict]:
    """List the members of a Discord server. Get server_id from list_servers."""
    return members.list_members(server_id, limit)


if __name__ == "__main__":
    # Claude Desktop starts the server with --stdio
    # Without it, the server runs on port 8010 for the Inspector
    if "--stdio" in sys.argv:
        mcp.run(transport="stdio")
    else:
        mcp.run(transport="streamable-http", host="127.0.0.1", port=8010)
