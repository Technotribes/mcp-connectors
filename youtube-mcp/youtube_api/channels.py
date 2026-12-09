"""Channel details and the latest uploads of a channel."""
import re

from mcp.server.mcpserver.exceptions import ToolError

from youtube_api.client import call_youtube
from youtube_api.formatting import channel_link, clean_text, read_channel, to_number, trim_text, video_link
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


def tidy_channel(item):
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


def get_channel(channel):
    return tidy_channel(find_channel(channel, "snippet,statistics,contentDetails"))


def get_channels(channel_list):
    """Details of up to 50 channels in one request. Each one is a channel ID or a link with a channel ID."""
    if not 1 <= len(channel_list) <= 50:
        raise ToolError("Give between 1 and 50 channels.")
    ids = []
    handles = []
    for text in channel_list:
        kind, value = read_channel(text)
        (ids if kind == "id" else handles).append(value)
    found = []
    if ids:
        data = call_youtube("channels", {"part": "snippet,statistics,contentDetails", "id": ",".join(ids)}, cost=1)
        found += [tidy_channel(item) for item in data.get("items", [])]
    # YouTube looks up only one handle per request
    for handle in handles:
        data = call_youtube("channels", {"part": "snippet,statistics,contentDetails", "forHandle": handle}, cost=1)
        found += [tidy_channel(item) for item in data.get("items", [])]
    return {"channels": found, "requested": len(channel_list), "found": len(found)}


def channel_id_of(channel):
    kind, value = read_channel(channel)
    if kind == "id":
        return value
    return find_channel(channel, "id")["id"]


def list_channel_sections(channel):
    data = call_youtube("channelSections", {"part": "snippet,contentDetails", "channelId": channel_id_of(channel)}, cost=1)
    sections = []
    for item in data.get("items", []):
        snippet = item.get("snippet", {})
        details = item.get("contentDetails", {})
        sections.append({
            "type": snippet.get("type"),
            "title": snippet.get("title"),
            "position": snippet.get("position"),
            "playlist_ids": details.get("playlists") or [],
            "channel_ids": details.get("channels") or [],
        })
    return {"sections": sections}


def list_subscriptions(channel, max_results, order, page_token):
    if order not in ("alphabetical", "relevance"):
        raise ToolError("order must be alphabetical or relevance.")
    if not 1 <= max_results <= 50:
        raise ToolError("max_results must be between 1 and 50.")
    params = {
        "part": "snippet",
        "channelId": channel_id_of(channel),
        "maxResults": max_results,
        "order": order,
        "pageToken": page_token.strip(),
    }
    data = call_youtube("subscriptions", params, cost=1)
    subscriptions = []
    for item in data.get("items", []):
        snippet = item.get("snippet", {})
        target = snippet.get("resourceId", {}).get("channelId")
        subscriptions.append({
            "channel_id": target,
            "title": snippet.get("title"),
            "description": trim_text(snippet.get("description"), 200),
            "subscribed_at": snippet.get("publishedAt"),
            "link": channel_link(target),
        })
    return {
        "subscriptions": subscriptions,
        "total": data.get("pageInfo", {}).get("totalResults"),
        "next_page_token": data.get("nextPageToken"),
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
            "title": clean_text(item.get("snippet", {}).get("title")),
            "published_at": item.get("contentDetails", {}).get("videoPublishedAt"),
            "link": video_link(video_id),
        })
    if with_stats and uploads:
        details = get_videos([upload["id"] for upload in uploads], short=True)
        by_id = {video["id"]: video for video in details["videos"]}
        uploads = [by_id.get(upload["id"], upload) for upload in uploads]
    return {"uploads": uploads, "next_page_token": data.get("nextPageToken")}


def get_channel_branding(channel):
    item = find_channel(channel, "snippet,brandingSettings,topicDetails,status")
    snippet = item.get("snippet", {})
    branding = item.get("brandingSettings", {})
    channel_part = branding.get("channel", {})
    avatars = snippet.get("thumbnails", {})
    avatar = (avatars.get("high") or avatars.get("medium") or avatars.get("default") or {}).get("url")
    return {
        "id": item.get("id"),
        "title": snippet.get("title"),
        "keywords": channel_part.get("keywords"),
        "default_language": snippet.get("defaultLanguage") or channel_part.get("defaultLanguage"),
        "avatar_url": avatar,
        "banner_url": branding.get("image", {}).get("bannerExternalUrl"),
        "trailer_video_id": channel_part.get("unsubscribedTrailer"),
        "topics": [link.rstrip("/").split("/")[-1].replace("_", " ") for link in item.get("topicDetails", {}).get("topicCategories", [])],
        "made_for_kids": item.get("status", {}).get("madeForKids"),
        "privacy": item.get("status", {}).get("privacyStatus"),
        "link": channel_link(item.get("id")),
    }


MAX_PAGES = 10


def collect_uploads(channel, limit, stop_before=""):
    """Walk a channel's uploads, newest first. Stops at limit videos, at 10 pages, or when a video is older than stop_before (YYYY-MM-DD)."""
    playlist_id = find_uploads_playlist(channel)
    uploads = []
    page_token = ""
    pages = 0
    reached_end = False
    while pages < MAX_PAGES and len(uploads) < limit:
        params = {"part": "snippet,contentDetails", "playlistId": playlist_id, "maxResults": 50, "pageToken": page_token}
        data = call_youtube("playlistItems", params, cost=1)
        pages += 1
        for item in data.get("items", []):
            published = item.get("contentDetails", {}).get("videoPublishedAt") or ""
            if stop_before and published and published[:10] < stop_before:
                return uploads, pages, True
            video_id = item.get("contentDetails", {}).get("videoId")
            uploads.append({
                "id": video_id,
                "title": clean_text(item.get("snippet", {}).get("title")),
                "published_at": published,
                "link": video_link(video_id),
            })
        page_token = data.get("nextPageToken") or ""
        if not page_token:
            reached_end = True
            break
    return uploads[:limit], pages, reached_end


def add_stats(uploads):
    """Add views, likes, comments and length to each upload, 50 at a time."""
    detailed = []
    for start in range(0, len(uploads), 50):
        batch = uploads[start:start + 50]
        data = get_videos([item["id"] for item in batch], short=True)
        by_id = {video["id"]: video for video in data["videos"]}
        detailed += [by_id.get(item["id"], item) for item in batch]
    return detailed


def list_channel_videos_between(channel, published_after, published_before, with_stats, max_videos):
    if not 1 <= max_videos <= 500:
        raise ToolError("max_videos must be between 1 and 500.")
    after = published_after.strip()
    before = published_before.strip()
    for value in (after, before):
        if value and not re.match(r"^\d{4}-\d{2}-\d{2}$", value):
            raise ToolError("Dates must look like 2026-12-01.")
    if not after and not before:
        raise ToolError("Give published_after, published_before or both.")
    uploads, pages, finished = collect_uploads(channel, 500 if before else max_videos + 500, stop_before=after)
    chosen = [item for item in uploads if not before or item["published_at"][:10] <= before]
    truncated = len(chosen) > max_videos or not finished
    chosen = chosen[:max_videos]
    if with_stats and chosen:
        chosen = add_stats(chosen)
    return {
        "videos": chosen,
        "count": len(chosen),
        "may_be_incomplete": truncated,
        "note": "May be incomplete when the channel has very many uploads in this range. Narrow the dates or raise max_videos." if truncated else "",
    }


def get_channel_top_uploads(channel, scan_latest, top):
    if not 1 <= scan_latest <= 500:
        raise ToolError("scan_latest must be between 1 and 500.")
    if not 1 <= top <= 50:
        raise ToolError("top must be between 1 and 50.")
    uploads, pages, finished = collect_uploads(channel, scan_latest)
    detailed = add_stats(uploads)
    ranked = sorted(detailed, key=lambda video: video.get("view_count") or 0, reverse=True)
    return {
        "videos": ranked[:top],
        "videos_scanned": len(detailed),
        "note": f"Ranked by views among the latest {len(detailed)} uploads of this channel only, not all its videos.",
    }
