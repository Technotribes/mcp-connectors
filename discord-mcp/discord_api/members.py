from discord_api.client import get_from_discord


def list_members(server_id, limit=50):
    # Discord allows 1 to 1000 members in one request
    limit = max(1, min(limit, 1000))
    all_members = get_from_discord(f"/guilds/{server_id}/members?limit={limit}")
    result = []

    for member in all_members:
        user = member["user"]
        member_info = {
            "id": user["id"],
            "username": user["username"],
            "nickname": member.get("nick"),
            "is_bot": user.get("bot", False),
        }
        result.append(member_info)

    return result
