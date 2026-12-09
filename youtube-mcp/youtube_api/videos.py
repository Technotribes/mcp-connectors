"""Details of videos: title, counts, length and description."""
import re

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


def get_one_video(video, parts):
    """Ask for one video with the given parts. Returns the raw item."""
    video_id = read_video_id(video)
    data = call_youtube("videos", {"part": parts, "id": video_id}, cost=1)
    items = data.get("items") or []
    if not items:
        raise ToolError("Video not found. It may be private or deleted.")
    return items[0]


def get_video_live_details(video):
    item = get_one_video(video, "snippet,liveStreamingDetails")
    live = item.get("liveStreamingDetails")
    result = {
        "id": item.get("id"),
        "title": item.get("snippet", {}).get("title"),
        "live_status": item.get("snippet", {}).get("liveBroadcastContent"),
        "link": video_link(item.get("id")),
    }
    if not live:
        result["is_live_or_was_live"] = False
        return result
    result.update({
        "is_live_or_was_live": True,
        "scheduled_start": live.get("scheduledStartTime"),
        "actual_start": live.get("actualStartTime"),
        "actual_end": live.get("actualEndTime"),
        "watching_now": to_number(live.get("concurrentViewers")),
    })
    return result


def last_part(link):
    """A topic link such as https://en.wikipedia.org/wiki/Music becomes Music."""
    return link.rstrip("/").split("/")[-1].replace("_", " ")


def get_video_extras(video):
    item = get_one_video(video, "snippet,status,topicDetails,recordingDetails")
    status = item.get("status", {})
    topics = item.get("topicDetails", {})
    recording = item.get("recordingDetails", {})
    return {
        "id": item.get("id"),
        "title": item.get("snippet", {}).get("title"),
        "privacy": status.get("privacyStatus"),
        "license": status.get("license"),
        "can_be_embedded": status.get("embeddable"),
        "made_for_kids": status.get("madeForKids"),
        "public_stats_visible": status.get("publicStatsViewable"),
        "default_language": item.get("snippet", {}).get("defaultLanguage"),
        "audio_language": item.get("snippet", {}).get("defaultAudioLanguage"),
        "topics": [last_part(link) for link in topics.get("topicCategories", [])],
        "recording_date": recording.get("recordingDate"),
        "recording_place": recording.get("locationDescription"),
        "link": video_link(item.get("id")),
    }


def get_video_thumbnails(video):
    item = get_one_video(video, "snippet")
    sizes = item.get("snippet", {}).get("thumbnails", {})
    return {
        "id": item.get("id"),
        "title": item.get("snippet", {}).get("title"),
        "thumbnails": {
            name: {"url": size.get("url"), "width": size.get("width"), "height": size.get("height")}
            for name, size in sizes.items()
        },
    }


CHAPTER_LINE = re.compile(r"^\W*((?:\d{1,2}:)?\d{1,2}:\d{2})\W*\s+(.+?)\s*$")


def seconds_of(time_text):
    numbers = [int(part) for part in time_text.split(":")]
    total = 0
    for number in numbers:
        total = total * 60 + number
    return total


def get_video_chapters(video):
    item = get_one_video(video, "snippet")
    chapters = []
    for line in (item.get("snippet", {}).get("description") or "").splitlines():
        match = CHAPTER_LINE.match(line.strip())
        if match:
            chapters.append({"time": match.group(1), "seconds": seconds_of(match.group(1)), "title": match.group(2)})
    # YouTube shows chapters only when the list starts at 0:00 and has at least 3 entries
    valid = len(chapters) >= 3 and chapters[0]["seconds"] == 0
    return {
        "id": item.get("id"),
        "title": item.get("snippet", {}).get("title"),
        "has_chapters": valid,
        "chapters": chapters if valid else [],
        "note": "Read from the timestamps the creator wrote in the video description.",
        "link": video_link(item.get("id")),
    }
