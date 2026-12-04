from datetime import datetime, timedelta, timezone

from mcp.server.mcpserver.exceptions import ToolError

from discord_api.client import delete_from_discord, patch_to_discord, send_request

# Discord allows a timeout of 28 days at most
MAX_TIMEOUT_MINUTES = 28 * 24 * 60


def delete_message(channel_id, message_id):
    delete_from_discord(f"/channels/{channel_id}/messages/{message_id}")

    return {"deleted": True, "message_id": message_id}


def delete_channel(channel_id):
    channel = delete_from_discord(f"/channels/{channel_id}")

    return {"deleted": True, "channel_name": channel["name"]}


def timeout_member(server_id, user_id, minutes):
    if minutes < 0 or minutes > MAX_TIMEOUT_MINUTES:
        raise ToolError("Minutes must be between 0 and 40320 (28 days).")

    # 0 minutes removes an existing timeout
    if minutes == 0:
        end_time = None
    else:
        now = datetime.now(timezone.utc)
        end_time = (now + timedelta(minutes=minutes)).isoformat()

    body = {"communication_disabled_until": end_time}
    patch_to_discord(f"/guilds/{server_id}/members/{user_id}", body)

    return {"user_id": user_id, "timeout_until": end_time}


def kick_member(server_id, user_id):
    delete_from_discord(f"/guilds/{server_id}/members/{user_id}")

    return {"kicked": True, "user_id": user_id}


def ban_member(server_id, user_id):
    # empty body: the member's old messages are kept
    send_request("PUT", f"/guilds/{server_id}/bans/{user_id}", {})

    return {"banned": True, "user_id": user_id}


def unban_member(server_id, user_id):
    delete_from_discord(f"/guilds/{server_id}/bans/{user_id}")

    return {"unbanned": True, "user_id": user_id}
