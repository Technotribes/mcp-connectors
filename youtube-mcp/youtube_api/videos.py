"""Details of videos: title, counts, length and description."""
from mcp.server.mcpserver.exceptions import ToolError

from youtube_api.client import call_youtube
from youtube_api.formatting import read_video_id, readable_duration, to_number, trim_text, video_link

MAX_IDS = 50


def tidy_video(item, short=False):
    """Keep the useful parts of one video. short=True leaves out the long text."""
    snippet = item.get("snippet", {})
    stats = item.get("statistics", {})
    details = item.get("contentDetails", {})
    video = {
        "id": item.get("id"),
        "title": snippet.get("title"),
        "channel": snippet.get("channelTitle"),
        "channel_id": snippet.get("channelId"),
        "published_at": snippet.get("publishedAt"),
        "duration": readable_duration(details.get("duration")),
        "view_count": to_number(stats.get("viewCount")),
        "like_count": to_number(stats.get("likeCount")),
        "comment_count": to_number(stats.get("commentCount")),
        "live_status": snippet.get("liveBroadcastContent"),
        "link": video_link(item.get("id")),
    }
    if not short:
        video["description"] = trim_text(snippet.get("description"), 1500)
        video["tags"] = (snippet.get("tags") or [])[:20]
        video["category_id"] = snippet.get("categoryId")
        video["has_captions"] = details.get("caption") == "true"
    return video


def get_videos(video_ids, short=False):
    if not 1 <= len(video_ids) <= MAX_IDS:
        raise ToolError(f"Give between 1 and {MAX_IDS} videos.")
    ids = [read_video_id(text) for text in video_ids]
    params = {"part": "snippet,statistics,contentDetails", "id": ",".join(ids)}
    data = call_youtube("videos", params, cost=1)
    videos = [tidy_video(item, short) for item in data.get("items", [])]
    found = {video["id"] for video in videos}
    return {
        "videos": videos,
        "not_found": [video_id for video_id in ids if video_id not in found],
    }
