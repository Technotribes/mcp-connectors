"""Calls each YouTube tool once with your real key and prints a short summary.

Uses about 245 quota units. It never prints your API key.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from youtube_api import channels, charts, client, comments, links, playlists, search, videos


def main():
    found = search.search("python tutorial", "video", 2, "relevance", "", "", "", "", "any", "", "")
    print("search_videos:", [item["title"] for item in found["results"]])

    data = videos.get_videos(["https://youtu.be/jNQXAC9IVRw"])
    first = data["videos"][0]
    print("get_videos:", first["title"], "| views:", first["view_count"], "| length:", first["duration"])

    info = channels.get_channel("@Google")
    print("get_channel:", info["title"], "| subscribers:", info["subscriber_count"], "| videos:", info["video_count"])

    uploads = channels.get_channel_uploads("@Google", 3, True, "")
    print("get_channel_uploads:", [(item["title"], item.get("duration")) for item in uploads["uploads"]])

    lists = playlists.list_channel_playlists("@Google", 2, "")
    print("list_channel_playlists:", [item["title"] for item in lists["playlists"]])
    if lists["playlists"]:
        inside = playlists.get_playlist_items(lists["playlists"][0]["id"], 2, "")
        print("get_playlist_items:", [item["title"] for item in inside["items"]], "| total:", inside["total_in_playlist"])

    talk = comments.list_video_comments("jNQXAC9IVRw", 2, "relevance", "", "")
    print("list_video_comments:", [(c["author"], c["reply_count"]) for c in talk["comments"]])
    replied = [c for c in talk["comments"] if c["reply_count"]]
    if replied:
        answers = comments.get_comment_replies(replied[0]["id"], 2, "")
        print("get_comment_replies:", len(answers["replies"]), "replies")

    kinds = charts.list_video_categories("IN")
    print("list_video_categories:", len(kinds["categories"]), "categories, first:", kinds["categories"][0]["name"])
    popular = charts.list_most_popular("IN", "", 3, "")
    print("list_most_popular:", [video["title"] for video in popular["videos"]])

    several = channels.get_channels(["@Google", "@YouTube"])
    print("get_channels:", [item["title"] for item in several["channels"]])
    if lists["playlists"]:
        print("get_playlist:", playlists.get_playlist(lists["playlists"][0]["id"])["title"])
    sections = channels.list_channel_sections("@Google")
    print("list_channel_sections:", [item["type"] for item in sections["sections"]][:4])
    try:
        subs = channels.list_subscriptions("@Google", 3, "alphabetical", "")
        print("list_subscriptions:", [item["title"] for item in subs["subscriptions"]])
    except Exception as error:
        print("list_subscriptions:", error)
    live = search.find_live_streams("", "live", 2, "IN", "", "")
    print("find_live_streams:", [item["title"] for item in live["results"]])
    print("list_regions:", len(charts.list_regions()["regions"]), "| list_languages:", len(charts.list_languages()["languages"]))

    live_info = videos.get_video_live_details("jNQXAC9IVRw")
    print("get_video_live_details:", live_info["title"], "| live or was live:", live_info["is_live_or_was_live"])
    if live["results"]:
        stream = videos.get_video_live_details(live["results"][0]["id"])
        print("  on a real stream:", stream.get("live_status"), "| watching now:", stream.get("watching_now"))
    extras = videos.get_video_extras("jNQXAC9IVRw")
    print("get_video_extras:", extras["license"], "| embeddable:", extras["can_be_embedded"], "| topics:", extras["topics"])
    print("get_video_thumbnails:", list(videos.get_video_thumbnails("jNQXAC9IVRw")["thumbnails"].keys()))
    brand = channels.get_channel_branding("@Google")
    print("get_channel_branding:", brand["title"], "| banner:", bool(brand["banner_url"]), "| topics:", brand["topics"][:3])
    chat = comments.list_channel_comments("@Google", 2, "time", "", "")
    print("list_channel_comments:", [(c["author"], c["video_id"]) for c in chat["comments"]])

    between = channels.list_channel_videos_between("@Google", "2026-11-01", "2026-12-09", False, 100)
    print("list_channel_videos_between:", between["count"], "videos | incomplete:", between["may_be_incomplete"])
    top = channels.get_channel_top_uploads("@Google", 100, 3)
    print("get_channel_top_uploads:", [(v["title"][:30], v["view_count"]) for v in top["videos"]], "| scanned:", top["videos_scanned"])
    chap = videos.get_video_chapters("https://www.youtube.com/watch?v=aircAruvnKk")
    print("get_video_chapters:", chap["has_chapters"], [c["time"] + " " + c["title"][:20] for c in chap["chapters"][:3]])
    one = comments.list_video_comments("jNQXAC9IVRw", 1, "relevance", "", "")["comments"][0]["id"]
    print("get_comments:", len(comments.get_comments([one])["comments"]), "found")
    print("parse_youtube_link:", links.parse_youtube_link("https://youtu.be/jNQXAC9IVRw?list=PLabcdefghijkl")["type"], links.parse_youtube_link("@Google")["type"])

    print("quota:", client.get_quota_report()["units_used_since_connector_started"], "units")


if __name__ == "__main__":
    main()
