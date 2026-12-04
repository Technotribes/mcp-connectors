from discord_api.client import delete_from_discord, get_from_discord, put_to_discord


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


def add_role(server_id, user_id, role_id):
    put_to_discord(f"/guilds/{server_id}/members/{user_id}/roles/{role_id}")

    return {"user_id": user_id, "role_id": role_id, "added": True}


def remove_role(server_id, user_id, role_id):
    delete_from_discord(f"/guilds/{server_id}/members/{user_id}/roles/{role_id}")

    return {"user_id": user_id, "role_id": role_id, "removed": True}
