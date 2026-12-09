import sys

from mcp.server.mcpserver import MCPServer

import server_instructions
from tool_labels import READ_ONLY
from twitch_api import channels, chat, clips, client, games, schedule, search, streams, teams, users, videos

mcp = MCPServer("twitch-connector", instructions=server_instructions.TEXT)


@mcp.tool(annotations=READ_ONLY)
def get_users(users_list: list[str]) -> dict:
    """Look up Twitch users and channels: display name, id, account type, description, profile picture and creation date. Each item can be a channel name, an @name, a twitch.tv link or a numeric id. Up to 100 at once. Names that do not exist are listed in not_found."""
    return users.get_users(users_list)


@mcp.tool(annotations=READ_ONLY)
def get_streams(channels_list: list[str] = [], game_ids: list[str] = [], language: str = "",
                stream_type: str = "live", first: int = 20, cursor: str = "") -> dict:
    """List streams that are live now, with title, game, viewer count, start time, language and tags. With channels_list (names or links) it shows only those channels and says which are not live. With game_ids it shows streams of those games. With neither it shows the most watched streams overall. language is a code such as en or hi. first: 1 to 100. Use next_cursor as cursor for the next page. This is a snapshot of the moment."""
    return streams.get_streams(channels_list, game_ids, language, stream_type, first, cursor)


@mcp.tool(annotations=READ_ONLY)
def get_top_games(first: int = 20, cursor: str = "") -> dict:
    """List the games and categories with the most viewers on Twitch right now, most watched first. first: 1 to 100. Use next_cursor as cursor for the next page."""
    return games.get_top_games(first, cursor)


@mcp.tool(annotations=READ_ONLY)
def get_games(names: list[str] = [], ids: list[str] = []) -> dict:
    """Look up games by exact name or by id, to get the game id that other tools need. Up to 100 at once. To find a game by part of its name use search_categories."""
    return games.get_games(names, ids)


@mcp.tool(annotations=READ_ONLY)
def search_channels(query: str, live_only: bool = False, first: int = 20, cursor: str = "") -> dict:
    """Search Twitch channels by name or title text. live_only keeps only channels that are live now. first: 1 to 100. Use next_cursor as cursor for the next page."""
    return search.search_channels(query, live_only, first, cursor)


@mcp.tool(annotations=READ_ONLY)
def search_categories(query: str, first: int = 20, cursor: str = "") -> dict:
    """Search games and categories by part of the name. Gives the category id that other tools need. first: 1 to 100."""
    return search.search_categories(query, first, cursor)


@mcp.tool(annotations=READ_ONLY)
def get_channel_info(channels_list: list[str]) -> dict:
    """Show the public settings of channels: current title, game, language, tags, stream delay and content labels. Each item can be a channel name, a link or a numeric id. Up to 100 at once. This shows the channel's last settings even when it is offline."""
    return channels.get_channel_info(channels_list)


@mcp.tool(annotations=READ_ONLY)
def get_clips(channel: str = "", game_id: str = "", clip_ids: list[str] = [], started_after: str = "",
              started_before: str = "", first: int = 20, cursor: str = "") -> dict:
    """List clips with title, who clipped it, views, length and link. Give exactly one of: channel (name or link), game_id or clip_ids. started_after and started_before look like 2026-12-01. Clips come most viewed first. It gives information and the link, never the video file. first: 1 to 100."""
    return clips.get_clips(channel, game_id, clip_ids, started_after, started_before, first, cursor)


@mcp.tool(annotations=READ_ONLY)
def get_videos(channel: str = "", game_id: str = "", video_ids: list[str] = [], video_type: str = "all",
               sort: str = "time", period: str = "all", language: str = "", first: int = 20, cursor: str = "") -> dict:
    """List past broadcasts, highlights and uploads with title, length, views and link. Give exactly one of: channel (name or link), game_id or video_ids. video_type: all, archive (past streams), highlight or upload. sort: time, trending or views. period: all, day, week or month. It gives information and the link, never the video file. first: 1 to 100."""
    return videos.get_videos(channel, game_id, video_ids, video_type, sort, period, language, first, cursor)


@mcp.tool(annotations=READ_ONLY)
def get_channel_schedule(channel: str, start_from: str = "", first: int = 10, cursor: str = "") -> dict:
    """Show the planned streams of a channel: title, game, start and end time, and whether it repeats weekly. Also shows vacation dates. start_from looks like 2026-12-01. first: 1 to 25. Says so when the channel has no schedule."""
    return schedule.get_channel_schedule(channel, start_from, first, cursor)


@mcp.tool(annotations=READ_ONLY)
def get_team(name: str = "", team_id: str = "") -> dict:
    """Show a Twitch team: description, creation date and its members. Give either the team name (as in twitch.tv/team/NAME) or the team id."""
    return teams.get_team(name, team_id)


@mcp.tool(annotations=READ_ONLY)
def get_channel_teams(channel: str) -> dict:
    """List the teams that a channel belongs to. channel can be a name, a link or a numeric id."""
    return teams.get_channel_teams(channel)


@mcp.tool(annotations=READ_ONLY)
def get_global_emotes(first: int = 50, search: str = "") -> dict:
    """List the emotes that every Twitch user can use. There are over 300, so it shows the first 50 by default; first raises that (up to 500). search keeps only emotes whose name contains the text. The reply says the total."""
    return chat.get_global_emotes(first, search)


@mcp.tool(annotations=READ_ONLY)
def get_channel_emotes(channel: str) -> dict:
    """List the custom emotes of a channel, such as subscriber and follower emotes."""
    return chat.get_channel_emotes(channel)


@mcp.tool(annotations=READ_ONLY)
def get_chat_badges(channel: str = "", first: int = 50) -> dict:
    """List chat badges. With a channel it shows that channel's own badges (subscriber, bits). With no channel it shows the badges everyone has (hundreds), so it shows the first 50 by default; first raises that (up to 500). The reply says the total."""
    return chat.get_chat_badges(channel, first)


@mcp.tool(annotations=READ_ONLY)
def get_cheermotes(channel: str = "", first: int = 10) -> dict:
    """List the cheermotes (animated emotes used with Bits) and their Bits tiers. With a channel it also includes that channel's custom ones. Shows the first 10 by default; first raises that (up to 500). The reply says the total."""
    return chat.get_cheermotes(channel, first)


@mcp.tool(annotations=READ_ONLY)
def get_chat_settings(channel: str) -> dict:
    """Show the chat rules of a channel: slow mode, followers-only, subscribers-only, emote-only and unique chat."""
    return chat.get_chat_settings(channel)


@mcp.tool(annotations=READ_ONLY)
def get_content_labels() -> dict:
    """List Twitch's content classification labels, such as mature game or gambling, that channels can set."""
    return channels.get_content_labels()


@mcp.tool(annotations=READ_ONLY)
def get_rate_limit_status() -> dict:
    """Show how many requests Twitch said are left in the current minute at the last call. Twitch allows 800 a minute."""
    return client.get_rate_limit_report()


def main():
    # Claude Desktop starts the server with --stdio
    # Without it, the server runs on port 8014 for the Inspector
    if "--stdio" in sys.argv:
        mcp.run(transport="stdio")
    else:
        mcp.run(transport="streamable-http", host="127.0.0.1", port=8014)


if __name__ == "__main__":
    main()
