from discord_api.client import get_from_discord


def list_servers():
    all_servers = get_from_discord("/users/@me/guilds")
    result = []

    for server in all_servers:
        server_info = {
            "id": server["id"],
            "name": server["name"],
        }
        result.append(server_info)

    return result
