"""Playlists of a channel and the videos inside a playlist."""
import re

from mcp.server.mcpserver.exceptions import ToolError

from youtube_api.channels import find_channel
from youtube_api.client import call_youtube
from youtube_api.formatting import clean_text, split_link, to_number, trim_text, video_link
from youtube_api.formatting import read_channel
from urllib.parse import parse_qs

PLAYLIST_ID_PATTERN = re.compile(r"^(PL|UU|LL|FL|OL|RD)[A-Za-z0-9_-]{10,}$")


def read_playlist_id(text):
    """Accept a playlist ID or a playlist link and return the ID."""
    text = text.strip()
    if PLAYLIST_ID_PATTERN.match(text):
        return text
    host, parts, query = split_link(text)
    playlist_id = parse_qs(query).get("list", [None])[0]
    if playlist_id and PLAYLIST_ID_PATTERN.match(playlist_id):
        return playlist_id
    raise ToolError(f"'{text}' is not a YouTube playlist ID or link.")


def list_channel_playlists(channel, max_results, page_token):
    if not 1 <= max_results <= 50:
        raise ToolError("max_results must be between 1 and 50.")
    kind, value = read_channel(channel)
    if kind == "id":
        channel_id = value
    else:
        channel_id = find_channel(channel, "id")["id"]
    params = {
        "part": "snippet,contentDetails",
        "channelId": channel_id,
        "maxResults": max_results,
        "pageToken": page_token.strip(),
    }
    data = call_youtube("playlists", params, cost=1)
    playlists = []
    for item in data.get("items", []):
        snippet = item.get("snippet", {})
        playlists.append({
            "id": item.get("id"),
            "title": clean_text(snippet.get("title")),
            "description": trim_text(snippet.get("description"), 300),
            "video_count": to_number(item.get("contentDetails", {}).get("itemCount")),
            "published_at": snippet.get("publishedAt"),
            "link": f"https://www.youtube.com/playlist?list={item.get('id')}",
        })
    return {"playlists": playlists, "next_page_token": data.get("nextPageToken")}


def get_playlist_items(playlist, max_results, page_token):
    if not 1 <= max_results <= 50:
        raise ToolError("max_results must be between 1 and 50.")
    params = {
        "part": "snippet,contentDetails",
        "playlistId": read_playlist_id(playlist),
        "maxResults": max_results,
        "pageToken": page_token.strip(),
    }
    data = call_youtube("playlistItems", params, cost=1)
    items = []
    for item in data.get("items", []):
        snippet = item.get("snippet", {})
        video_id = item.get("contentDetails", {}).get("videoId")
        items.append({
            "position": snippet.get("position"),
            "id": video_id,
            "title": clean_text(snippet.get("title")),
            "channel": snippet.get("videoOwnerChannelTitle"),
            "published_at": item.get("contentDetails", {}).get("videoPublishedAt"),
            "link": video_link(video_id),
        })
    return {
        "items": items,
        "total_in_playlist": data.get("pageInfo", {}).get("totalResults"),
        "next_page_token": data.get("nextPageToken"),
    }


def get_playlist(playlist):
    params = {"part": "snippet,contentDetails", "id": read_playlist_id(playlist)}
    data = call_youtube("playlists", params, cost=1)
    items = data.get("items") or []
    if not items:
        raise ToolError("Playlist not found. It may be private or deleted.")
    item = items[0]
    snippet = item.get("snippet", {})
    return {
        "id": item.get("id"),
        "title": clean_text(snippet.get("title")),
        "description": trim_text(snippet.get("description"), 1000),
        "channel": snippet.get("channelTitle"),
        "channel_id": snippet.get("channelId"),
        "video_count": to_number(item.get("contentDetails", {}).get("itemCount")),
        "published_at": snippet.get("publishedAt"),
        "link": f"https://www.youtube.com/playlist?list={item.get('id')}",
    }
