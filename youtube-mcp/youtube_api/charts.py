"""Video categories and the most popular videos of a country."""
from mcp.server.mcpserver.exceptions import ToolError

from youtube_api.client import call_youtube
from youtube_api.videos import tidy_video


def list_video_categories(region_code):
    region = region_code.strip().upper() or "US"
    data = call_youtube("videoCategories", {"part": "snippet", "regionCode": region}, cost=1)
    categories = []
    for item in data.get("items", []):
        snippet = item.get("snippet", {})
        categories.append({
            "id": item.get("id"),
            "name": snippet.get("title"),
            "can_be_used_for_most_popular": snippet.get("assignable"),
        })
    return {"region": region, "categories": categories}


def list_most_popular(region_code, category_id, max_results, page_token):
    if not 1 <= max_results <= 50:
        raise ToolError("max_results must be between 1 and 50.")
    params = {
        "part": "snippet,statistics,contentDetails",
        "chart": "mostPopular",
        "regionCode": region_code.strip().upper() or "US",
        "videoCategoryId": category_id.strip(),
        "maxResults": max_results,
        "pageToken": page_token.strip(),
    }
    data = call_youtube("videos", params, cost=1)
    return {
        "videos": [tidy_video(item, short=True) for item in data.get("items", [])],
        "next_page_token": data.get("nextPageToken"),
    }


def list_regions():
    data = call_youtube("i18nRegions", {"part": "snippet", "hl": "en"}, cost=1)
    regions = [{"code": item.get("id"), "name": item.get("snippet", {}).get("name")} for item in data.get("items", [])]
    return {"regions": regions}


def list_languages():
    data = call_youtube("i18nLanguages", {"part": "snippet", "hl": "en"}, cost=1)
    languages = [{"code": item.get("id"), "name": item.get("snippet", {}).get("name")} for item in data.get("items", [])]
    return {"languages": languages}
