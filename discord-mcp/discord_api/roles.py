from discord_api.client import get_from_discord


def list_roles(server_id):
    all_roles = get_from_discord(f"/guilds/{server_id}/roles")
    result = []

    for role in all_roles:
        role_info = {
            "id": role["id"],
            "name": role["name"],
        }
        result.append(role_info)

    return result
