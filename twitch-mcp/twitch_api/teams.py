"""Twitch teams."""
from mcp.server.mcpserver.exceptions import ToolError

from twitch_api.client import call_twitch
from twitch_api.formatting import channel_link, trim_text
from twitch_api.users import resolve_one


def tidy_team(item, with_members):
    team = {
        "id": item.get("id"),
        "name": item.get("team_name"),
        "display_name": item.get("team_display_name"),
        "info": trim_text(item.get("info"), 500),
        "created_at": item.get("created_at"),
        "link": f"https://www.twitch.tv/team/{item.get('team_name')}",
    }
    if with_members:
        team["members"] = [
            {"login": member.get("user_login"), "name": member.get("user_name"), "link": channel_link(member.get("user_login"))}
            for member in item.get("users", [])
        ]
    return team


def get_team(name, team_id):
    if bool(name.strip()) == bool(team_id.strip()):
        raise ToolError("Give either the team name or the team id.")
    params = {"name": name.strip()} if name.strip() else {"id": team_id.strip()}
    data = call_twitch("teams", params, allow_not_found=True)
    if data is None or not data.get("data"):
        raise ToolError("Team not found.")
    return tidy_team(data["data"][0], with_members=True)


def get_channel_teams(channel):
    data = call_twitch("teams/channel", {"broadcaster_id": resolve_one(channel)}, allow_not_found=True)
    if data is None:
        return {"teams": []}
    return {"teams": [tidy_team(item, with_members=False) for item in data.get("data", [])]}
