"""Public comments on a video and the replies to a comment."""
from mcp.server.mcpserver.exceptions import ToolError

from youtube_api.channels import channel_id_of
from youtube_api.client import call_youtube
from youtube_api.formatting import read_video_id, to_number, trim_text

ORDERS = ["relevance", "time"]


def tidy_comment(comment):
    snippet = comment.get("snippet", {})
    return {
        "id": comment.get("id"),
        "author": snippet.get("authorDisplayName"),
        "text": trim_text(snippet.get("textOriginal") or snippet.get("textDisplay"), 1000),
        "like_count": to_number(snippet.get("likeCount")),
        "published_at": snippet.get("publishedAt"),
        "edited_at": snippet.get("updatedAt") if snippet.get("updatedAt") != snippet.get("publishedAt") else None,
    }


def list_video_comments(video, max_results, order, page_token, search_text):
    if order not in ORDERS:
        raise ToolError(f"order must be one of: {', '.join(ORDERS)}")
    if not 1 <= max_results <= 100:
        raise ToolError("max_results must be between 1 and 100.")
    params = {
        "part": "snippet",
        "videoId": read_video_id(video),
        "maxResults": max_results,
        "order": order,
        "textFormat": "plainText",
        "searchTerms": search_text.strip(),
        "pageToken": page_token.strip(),
    }
    data = call_youtube("commentThreads", params, cost=1)
    threads = []
    for item in data.get("items", []):
        top = item.get("snippet", {})
        comment = tidy_comment(top.get("topLevelComment", {}))
        comment["reply_count"] = to_number(top.get("totalReplyCount"))
        threads.append(comment)
    return {"comments": threads, "next_page_token": data.get("nextPageToken")}


def get_comment_replies(comment_id, max_results, page_token):
    if not comment_id.strip():
        raise ToolError("Give the id of the comment.")
    if not 1 <= max_results <= 100:
        raise ToolError("max_results must be between 1 and 100.")
    params = {
        "part": "snippet",
        "parentId": comment_id.strip(),
        "maxResults": max_results,
        "textFormat": "plainText",
        "pageToken": page_token.strip(),
    }
    data = call_youtube("comments", params, cost=1)
    return {
        "replies": [tidy_comment(item) for item in data.get("items", [])],
        "next_page_token": data.get("nextPageToken"),
    }


def list_channel_comments(channel, max_results, order, search_text, page_token):
    if order not in ORDERS:
        raise ToolError(f"order must be one of: {', '.join(ORDERS)}")
    if not 1 <= max_results <= 100:
        raise ToolError("max_results must be between 1 and 100.")
    params = {
        "part": "snippet",
        "allThreadsRelatedToChannelId": channel_id_of(channel),
        "maxResults": max_results,
        "order": order,
        "textFormat": "plainText",
        "searchTerms": search_text.strip(),
        "pageToken": page_token.strip(),
    }
    data = call_youtube("commentThreads", params, cost=1)
    threads = []
    for item in data.get("items", []):
        top = item.get("snippet", {})
        comment = tidy_comment(top.get("topLevelComment", {}))
        comment["reply_count"] = to_number(top.get("totalReplyCount"))
        comment["video_id"] = top.get("videoId")
        threads.append(comment)
    return {"comments": threads, "next_page_token": data.get("nextPageToken")}


def get_comments(comment_ids):
    ids = [text.strip() for text in comment_ids if text.strip()]
    if not 1 <= len(ids) <= 50:
        raise ToolError("Give between 1 and 50 comment ids.")
    data = call_youtube("comments", {"part": "snippet", "id": ",".join(ids), "textFormat": "plainText"}, cost=1)
    found = [tidy_comment(item) for item in data.get("items", [])]
    have = {item["id"] for item in found}
    return {"comments": found, "not_found": [item for item in ids if item not in have]}
