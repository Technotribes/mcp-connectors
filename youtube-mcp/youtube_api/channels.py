"""Channel details and the latest uploads of a channel."""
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
