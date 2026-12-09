"""Channel details and the latest uploads of a channel."""
from mcp.server.mcpserver.exceptions import ToolError

from youtube_api.client import call_youtube
from youtube_api.formatting import channel_link, read_channel, to_number, trim_text, video_link
from youtube_api.videos import get_videos

NOT_FOUND_TEXT = "No channel found. Use search_videos with kind channel to find it."


def find_channel(channel, parts):
    """Look a channel up by its ID or @handle."""
    kind, value = read_channel(channel)
    key = "id" if kind == "id" else "forHandle"
    data = call_youtube("channels", {"part": parts, key: value}, cost=1)
    items = data.get("items") or []
    if not items:
        raise ToolError(NOT_FOUND_TEXT)
    return items[0]


def get_channel(channel):
    item = find_channel(channel, "snippet,statistics,contentDetails")
    snippet = item.get("snippet", {})
    stats = item.get("statistics", {})
    related = item.get("contentDetails", {}).get("relatedPlaylists", {})
    return {
        "id": item.get("id"),
        "title": snippet.get("title"),
        "handle": snippet.get("customUrl"),
        "description": trim_text(snippet.get("description"), 1000),
        "country": snippet.get("country"),
        "created_at": snippet.get("publishedAt"),
        "subscriber_count": to_number(stats.get("subscriberCount")),
        "subscribers_hidden": bool(stats.get("hiddenSubscriberCount")),
        "video_count": to_number(stats.get("videoCount")),
        "view_count": to_number(stats.get("viewCount")),
        "uploads_playlist_id": related.get("uploads"),
        "link": channel_link(item.get("id")),
    }


def find_uploads_playlist(channel):
    """Every channel keeps its uploads in a playlist whose ID is the channel ID with UU at the start."""
    kind, value = read_channel(channel)
    if kind == "id":
        return "UU" + value[2:]
    item = find_channel(channel, "contentDetails")
    return item.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads")


def get_channel_uploads(channel, max_results, with_stats, page_token):
    if not 1 <= max_results <= 50:
        raise ToolError("max_results must be between 1 and 50.")
    playlist_id = find_uploads_playlist(channel)
    params = {
        "part": "snippet,contentDetails",
        "playlistId": playlist_id,
        "maxResults": max_results,
        "pageToken": page_token.strip(),
    }
    data = call_youtube("playlistItems", params, cost=1)
    uploads = []
    for item in data.get("items", []):
        video_id = item.get("contentDetails", {}).get("videoId")
        uploads.append({
            "id": video_id,
            "title": item.get("snippet", {}).get("title"),
            "published_at": item.get("contentDetails", {}).get("videoPublishedAt"),
            "link": video_link(video_id),
        })
    if with_stats and uploads:
        details = get_videos([upload["id"] for upload in uploads], short=True)
        by_id = {video["id"]: video for video in details["videos"]}
        uploads = [by_id.get(upload["id"], upload) for upload in uploads]
    return {"uploads": uploads, "next_page_token": data.get("nextPageToken")}
