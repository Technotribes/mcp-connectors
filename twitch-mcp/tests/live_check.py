"""Calls the main tools once with your real Twitch login and prints a short summary.

Uses about 25 requests (Twitch allows 800 a minute). It never prints your
Client ID, secret or token.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from twitch_api import channels, chat, clips, client, games, schedule, search, streams, teams, users, videos


def main():
    found = users.get_users(["twitch", "ninja"])
    print("get_users:", [(u["display_name"], u["broadcaster_type"]) for u in found["users"]])

    top = streams.get_streams([], [], "", "live", 3, "")
    print("get_streams (most watched):", [(s["name"], s["viewer_count"]) for s in top["streams"]])

    named = streams.get_streams(["twitch", "ninja"], [], "", "live", 5, "")
    print("get_streams (named): live:", [s["name"] for s in named["streams"]], "| not live:", named["not_live"])

    hot = games.get_top_games(3, "")
    print("get_top_games:", [g["name"] for g in hot["games"]])
    print("get_games:", [g["name"] for g in games.get_games(["Minecraft"], [])["games"]])

    print("search_channels:", [c["name"] for c in search.search_channels("music", False, 3, "")["channels"]])
    print("search_categories:", [c["name"] for c in search.search_categories("rpg", 3, "")["categories"]])

    info = channels.get_channel_info(["twitch"])
    print("get_channel_info:", [(c["name"], c["game"], c["language"]) for c in info["channels"]])

    print("get_clips:", [(c["title"][:30], c["view_count"]) for c in clips.get_clips("twitch", "", [], "", "", 3, "")["clips"]])
    print("get_videos:", [(v["title"][:30], v["type"]) for v in videos.get_videos("twitch", "", [], "all", "time", "all", "", 3, "")["videos"]])
    print("get_channel_schedule:", len(schedule.get_channel_schedule("twitch", "", 3, "")["segments"]), "segments")

    print("get_channel_teams:", [t["display_name"] for t in teams.get_channel_teams("twitch")["teams"]][:3])
    team_list = teams.get_channel_teams("twitch")["teams"]
    if team_list:
        one_team = teams.get_team("", team_list[0]["id"])
        print("get_team:", one_team["display_name"], "with", len(one_team["members"]), "members")
    else:
        print("get_team: skipped, the channel has no team")
    print("get_global_emotes:", chat.get_global_emotes(50, "")["shown"], "of", chat.get_global_emotes(50, "")["total"], "emotes")
    print("get_channel_emotes:", len(chat.get_channel_emotes("twitch")["emotes"]), "emotes")
    print("get_chat_badges:", chat.get_chat_badges("", 50)["shown"], "of", chat.get_chat_badges("", 50)["total"], "global badges")
    print("get_cheermotes:", [c["prefix"] for c in chat.get_cheermotes("", 10)["cheermotes"]][:3])
    print("get_chat_settings:", chat.get_chat_settings("twitch"))
    print("get_content_labels:", len(channels.get_content_labels()["labels"]), "labels")
    print("rate limit:", client.get_rate_limit_report()["requests_left_in_this_minute_at_last_call"], "left")


if __name__ == "__main__":
    main()
