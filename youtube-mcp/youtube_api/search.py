"""Search YouTube for videos, channels or playlists."""
from mcp.server.mcpserver.exceptions import ToolError

from youtube_api.client import call_youtube
from youtube_api.formatting import channel_link, clean_text, to_start_of_day, trim_text, video_link

SEARCH_COST = 100
KINDS = ["video", "channel", "playlist"]
ORDERS = ["relevance", "date", "rating", "title", "videoCount", "viewCount"]
DURATIONS = ["any", "short", "medium", "long"]


def make_link(kind, item_id):
    if kind == "video":
        return video_link(item_id)
    if kind == "channel":
        return channel_link(item_id)
    return f"https://www.youtube.com/playlist?list={item_id}"


def tidy_result(item):
    """Keep the useful parts of one search result."""
    raw_id = item.get("id", {})
    kind = raw_id.get("kind", "").replace("youtube#", "")
    item_id = raw_id.get(kind + "Id")
    snippet = item.get("snippet", {})
    return {
        "type": kind,
        "id": item_id,
        "title": clean_text(snippet.get("title")),
        "channel": clean_text(snippet.get("channelTitle")),
        "channel_id": snippet.get("channelId"),
        "published_at": snippet.get("publishedAt"),
        "description": trim_text(snippet.get("description"), 300),
        "live_status": snippet.get("liveBroadcastContent"),
        "link": make_link(kind, item_id),
    }


def search(query, kind, max_results, order, published_after, published_before,
           region_code, language, duration, channel_id, page_token):
    if kind not in KINDS:
        raise ToolError(f"kind must be one of: {', '.join(KINDS)}")
    if order not in ORDERS:
        raise ToolError(f"order must be one of: {', '.join(ORDERS)}")
    if duration not in DURATIONS:
        raise ToolError(f"duration must be one of: {', '.join(DURATIONS)}")
    if not 1 <= max_results <= 50:
        raise ToolError("max_results must be between 1 and 50.")
    if not query.strip() and not channel_id.strip():
        raise ToolError("Give a search text or a channel_id.")

    params = {
        "part": "snippet",
        "q": query.strip(),
        "type": kind,
        "order": order,
        "maxResults": max_results,
        "publishedAfter": to_start_of_day(published_after),
        "publishedBefore": to_start_of_day(published_before),
        "regionCode": region_code.strip().upper(),
        "relevanceLanguage": language.strip().lower(),
        "channelId": channel_id.strip(),
        "pageToken": page_token.strip(),
    }
    # YouTube allows the duration filter only for video search
    if kind == "video" and duration != "any":
        params["videoDuration"] = duration

    data = call_youtube("search", params, cost=SEARCH_COST)
    return {
        "results": [tidy_result(item) for item in data.get("items", [])],
        "total_results_estimate": data.get("pageInfo", {}).get("totalResults"),
        "next_page_token": data.get("nextPageToken"),
        "quota_cost": SEARCH_COST,
    }


def find_live_streams(query, event_type, max_results, region_code, language, page_token):
    if event_type not in ("live", "upcoming"):
        raise ToolError("event_type must be live or upcoming.")
    if not 1 <= max_results <= 50:
        raise ToolError("max_results must be between 1 and 50.")
    params = {
        "part": "snippet",
        "type": "video",
        "eventType": event_type,
        "q": query.strip(),
        "maxResults": max_results,
        "regionCode": region_code.strip().upper(),
        "relevanceLanguage": language.strip().lower(),
        "pageToken": page_token.strip(),
    }
    data = call_youtube("search", params, cost=SEARCH_COST)
    return {
        "results": [tidy_result(item) for item in data.get("items", [])],
        "next_page_token": data.get("nextPageToken"),
        "quota_cost": SEARCH_COST,
    }
