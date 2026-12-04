from mcp.server.mcpserver.exceptions import ToolError

from discord_api.client import post_to_discord


def create_invite(channel_id, hours=24, max_uses=1):
    # no never-ending or unlimited invites
    if hours < 1 or hours > 168:
        raise ToolError("Hours must be between 1 and 168 (7 days).")

    if max_uses < 1 or max_uses > 100:
        raise ToolError("Max uses must be between 1 and 100.")

    body = {"max_age": hours * 3600, "max_uses": max_uses, "unique": True}
    invite = post_to_discord(f"/channels/{channel_id}/invites", body)

    return {
        "link": f"https://discord.gg/{invite['code']}",
        "hours": hours,
        "max_uses": max_uses,
    }
