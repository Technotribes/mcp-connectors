import os
import sys

from mcp.server.mcpserver import MCPServer

import community_tools
import danger_tools
import extra_tools
import manage_tools
import server_instructions

from discord_api import channels, members, messages, reactions, roles, servers, threads
from tool_labels import READ_ONLY, WRITE

mcp = MCPServer("discord-connector", instructions=server_instructions.TEXT)


@mcp.tool(annotations=READ_ONLY)
def list_servers() -> list[dict]:
    """List the Discord servers this bot has joined, with their IDs."""
    return servers.list_servers()


@mcp.tool(annotations=READ_ONLY)
def list_channels(server_id: str) -> list[dict]:
    """List the text channels in a Discord server. Get server_id from list_servers."""
    return channels.list_channels(server_id)


@mcp.tool(annotations=READ_ONLY)
def read_messages(channel_id: str, limit: int = 20) -> list[dict]:
    """Read recent messages from a Discord text channel. Get channel_id from list_channels."""
    return messages.read_messages(channel_id, limit)


@mcp.tool(annotations=WRITE)
def send_message(channel_id: str, content: str) -> dict:
    """Post a message in a Discord text channel as the bot (max 2000 characters). Other people can see it, so only send when the user asks."""
    return messages.send_message(channel_id, content)


@mcp.tool(annotations=READ_ONLY)
def list_members(server_id: str, limit: int = 50) -> list[dict]:
    """List the members of a Discord server. Get server_id from list_servers."""
    return members.list_members(server_id, limit)


@mcp.tool(annotations=READ_ONLY)
def list_roles(server_id: str) -> list[dict]:
    """List the roles in a Discord server. Get server_id from list_servers."""
    return roles.list_roles(server_id)


@mcp.tool(annotations=WRITE)
def reply_to_message(channel_id: str, message_id: str, content: str) -> dict:
    """Reply to a specific message as the bot. Get message_id from read_messages. Other people can see it, so only reply when the user asks."""
    return messages.reply_to_message(channel_id, message_id, content)


@mcp.tool(annotations=WRITE)
def add_reaction(channel_id: str, message_id: str, emoji: str) -> dict:
    """Add an emoji reaction to a message. emoji is the character itself, such as a thumbs up. Only react when the user asks."""
    return reactions.add_reaction(channel_id, message_id, emoji)


@mcp.tool(annotations=WRITE)
def create_thread(channel_id: str, message_id: str, name: str) -> dict:
    """Start a thread on a message. To post inside it, use send_message with the thread id as channel_id. Only create a thread when the user asks."""
    return threads.create_thread(channel_id, message_id, name)


extra_tools.register(mcp)
community_tools.register(mcp)

# Switch on in .env with: ENABLE_MANAGE_TOOLS=true
if os.getenv("ENABLE_MANAGE_TOOLS", "").lower() == "true":
    manage_tools.register(mcp)
    community_tools.register_manage(mcp)

# Deletes, kicks and bans. Switch on in .env with: ENABLE_DANGER_TOOLS=true
if os.getenv("ENABLE_DANGER_TOOLS", "").lower() == "true":
    danger_tools.register(mcp)


def main():
    # Claude Desktop starts the server with --stdio
    # Without it, the server runs on port 8010 for the Inspector
    if "--stdio" in sys.argv:
        mcp.run(transport="stdio")
    else:
        mcp.run(transport="streamable-http", host="127.0.0.1", port=8010)


if __name__ == "__main__":
    main()
