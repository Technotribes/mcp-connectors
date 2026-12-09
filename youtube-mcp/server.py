import sys

from mcp.server.mcpserver import MCPServer

import server_instructions
from tool_labels import READ_ONLY
from youtube_api import channels as channel_api
from youtube_api import charts, client, comments, links, playlists, search, videos

mcp = MCPServer("youtube-connector", instructions=server_instructions.TEXT)


@mcp.tool(annotations=READ_ONLY)
def search_videos(query: str = "", kind: str = "video", max_results: int = 10, order: str = "relevance",
                  published_after: str = "", published_before: str = "", region_code: str = "",
                  language: str = "", duration: str = "any", channel_id: str = "", page_token: str = "") -> dict:
    """Search YouTube. Costs 100 quota units per call, so use it sparingly. kind: video, channel or playlist. order: relevance, date, rating, title, videoCount or viewCount. published_after and published_before look like 2026-12-01. region_code is a country code such as IN. language is a code such as en or hi. duration (videos only): short (under 4 minutes), medium (4 to 20) or long (over 20). channel_id limits the search to one channel. max_results: 1 to 50. Use next_page_token as page_token for the next page."""
    return search.search(query, kind, max_results, order, published_after, published_before,
                         region_code, language, duration, channel_id, page_token)


@mcp.tool(annotations=READ_ONLY)
def get_videos(video_ids: list[str]) -> dict:
    """Get details of up to 50 videos at once: title, channel, publish date, length, views, likes, comment count, description and tags. Costs about 1 quota unit. Each item can be a video ID or a YouTube link."""
    return videos.get_videos(video_ids)


@mcp.tool(annotations=READ_ONLY)
def get_channel(channel: str) -> dict:
    """Get details of a channel: name, handle, description, country, subscribers, video count and total views. channel can be a channel ID (starts with UC), an @handle or a channel link. Costs 1 quota unit."""
    return channel_api.get_channel(channel)


@mcp.tool(annotations=READ_ONLY)
def get_channel_uploads(channel: str, max_results: int = 20, with_stats: bool = False, page_token: str = "") -> dict:
    """List the latest videos uploaded by a channel, newest first. Much cheaper than search (about 1 to 3 quota units). channel can be a channel ID, an @handle or a channel link. with_stats adds views, likes, comments and length for each video. max_results: 1 to 50. Use next_page_token as page_token for older videos."""
    return channel_api.get_channel_uploads(channel, max_results, with_stats, page_token)


@mcp.tool(annotations=READ_ONLY)
def list_channel_playlists(channel: str, max_results: int = 25, page_token: str = "") -> dict:
    """List the public playlists of a channel with their video counts. channel can be a channel ID, an @handle or a channel link. Costs about 1 to 2 quota units. max_results: 1 to 50."""
    return playlists.list_channel_playlists(channel, max_results, page_token)


@mcp.tool(annotations=READ_ONLY)
def get_playlist_items(playlist: str, max_results: int = 25, page_token: str = "") -> dict:
    """List the videos inside a playlist, in order. playlist can be a playlist ID or a playlist link. Costs 1 quota unit. max_results: 1 to 50. Use next_page_token as page_token for the next page. Use get_videos on the ids if you need views or likes."""
    return playlists.get_playlist_items(playlist, max_results, page_token)


@mcp.tool(annotations=READ_ONLY)
def list_video_comments(video: str, max_results: int = 20, order: str = "relevance",
                        search_text: str = "", page_token: str = "") -> dict:
    """Read the public top-level comments of a video. video can be a video ID or a link. order: relevance (top comments) or time (newest). search_text keeps only comments that contain those words. Each comment shows reply_count; use get_comment_replies with the comment id to read the replies. Costs 1 quota unit. max_results: 1 to 100. Comments can be turned off by the owner."""
    return comments.list_video_comments(video, max_results, order, page_token, search_text)


@mcp.tool(annotations=READ_ONLY)
def get_comment_replies(comment_id: str, max_results: int = 20, page_token: str = "") -> dict:
    """Read the replies to one comment. comment_id is the id from list_video_comments. Costs 1 quota unit. max_results: 1 to 100."""
    return comments.get_comment_replies(comment_id, max_results, page_token)


@mcp.tool(annotations=READ_ONLY)
def list_video_categories(region_code: str = "US") -> dict:
    """List YouTube video categories (such as Music or Gaming) with their ids for a country. region_code is a country code such as IN or US. Costs 1 quota unit."""
    return charts.list_video_categories(region_code)


@mcp.tool(annotations=READ_ONLY)
def list_most_popular(region_code: str = "US", category_id: str = "", max_results: int = 20, page_token: str = "") -> dict:
    """List the videos that are most popular on YouTube right now in a country. region_code is a country code such as IN. category_id (optional) comes from list_video_categories. Costs 1 quota unit. max_results: 1 to 50."""
    return charts.list_most_popular(region_code, category_id, max_results, page_token)


@mcp.tool(annotations=READ_ONLY)
def get_channels(channels: list[str]) -> dict:
    """Get details of up to 50 channels at once: name, handle, description, country, subscribers, video count and total views. Each item can be a channel ID, an @handle or a channel link. Costs about 1 quota unit per 50 channel IDs and 1 per @handle."""
    return channel_api.get_channels(channels)


@mcp.tool(annotations=READ_ONLY)
def get_playlist(playlist: str) -> dict:
    """Get details of one playlist: title, description, owner channel, number of videos and creation date. playlist can be a playlist ID or a link. Costs 1 quota unit. Use get_playlist_items to see the videos."""
    return playlists.get_playlist(playlist)


@mcp.tool(annotations=READ_ONLY)
def list_channel_sections(channel: str) -> dict:
    """List the shelves on a channel's home page, such as popular uploads, playlists or featured channels, with the playlist and channel ids in each. channel can be a channel ID, an @handle or a link. Costs about 1 to 2 quota units."""
    return channel_api.list_channel_sections(channel)


@mcp.tool(annotations=READ_ONLY)
def list_subscriptions(channel: str, max_results: int = 25, order: str = "alphabetical", page_token: str = "") -> dict:
    """List the channels that a channel subscribes to. This works only when the owner made the subscriptions public; otherwise it says they are private. order: alphabetical or relevance. max_results: 1 to 50. Costs about 1 to 2 quota units."""
    return channel_api.list_subscriptions(channel, max_results, order, page_token)


@mcp.tool(annotations=READ_ONLY)
def find_live_streams(query: str = "", event_type: str = "live", max_results: int = 10,
                      region_code: str = "", language: str = "", page_token: str = "") -> dict:
    """Find live streams that are on air now (event_type live) or scheduled (event_type upcoming). query is optional search text. region_code is a country code such as IN. Costs 100 quota units per call, so use it sparingly."""
    return search.find_live_streams(query, event_type, max_results, region_code, language, page_token)


@mcp.tool(annotations=READ_ONLY)
def list_regions() -> dict:
    """List the country codes that YouTube supports, such as IN or US, for the region_code settings of other tools. Costs 1 quota unit."""
    return charts.list_regions()


@mcp.tool(annotations=READ_ONLY)
def list_languages() -> dict:
    """List the language codes that YouTube supports, such as en or hi, for the language setting of search_videos. Costs 1 quota unit."""
    return charts.list_languages()


@mcp.tool(annotations=READ_ONLY)
def get_video_live_details(video: str) -> dict:
    """For a live or scheduled stream (or one that ended), show the scheduled start, actual start and end time, and how many people are watching now. video can be a video ID or a link. For an ordinary video it says it is not a live stream. Costs 1 quota unit."""
    return videos.get_video_live_details(video)


@mcp.tool(annotations=READ_ONLY)
def get_video_extras(video: str) -> dict:
    """Show extra details of a video: privacy, license, whether it can be embedded, made for kids, language, topics and recording date. video can be a video ID or a link. Costs 1 quota unit."""
    return videos.get_video_extras(video)


@mcp.tool(annotations=READ_ONLY)
def get_video_thumbnails(video: str) -> dict:
    """Give the links of a video's thumbnail pictures in each size. It only gives links; nothing is downloaded. video can be a video ID or a link. Costs 1 quota unit."""
    return videos.get_video_thumbnails(video)


@mcp.tool(annotations=READ_ONLY)
def get_channel_branding(channel: str) -> dict:
    """Show a channel's keywords, avatar and banner picture links, trailer video, topics and kids setting. channel can be a channel ID, an @handle or a link. Costs about 1 to 2 quota units."""
    return channel_api.get_channel_branding(channel)


@mcp.tool(annotations=READ_ONLY)
def list_channel_comments(channel: str, max_results: int = 20, order: str = "time",
                          search_text: str = "", page_token: str = "") -> dict:
    """Read public comments across all the videos of a channel, each with the video_id it was written on. order: time (newest) or relevance. search_text keeps only comments that contain those words. max_results: 1 to 100. Costs about 1 to 2 quota units. Comments on videos with comments turned off are not included."""
    return comments.list_channel_comments(channel, max_results, order, search_text, page_token)


@mcp.tool(annotations=READ_ONLY)
def list_channel_videos_between(channel: str, published_after: str = "", published_before: str = "",
                                with_stats: bool = False, max_videos: int = 100) -> dict:
    """List the videos a channel uploaded between two dates, newest first. Dates look like 2026-12-01 and both ends are included. Give one or both. with_stats adds views, likes, comments and length. Much cheaper than search: about 1 quota unit per 50 videos. channel can be a channel ID, an @handle or a link. max_videos: 1 to 500."""
    return channel_api.list_channel_videos_between(channel, published_after, published_before, with_stats, max_videos)


@mcp.tool(annotations=READ_ONLY)
def get_channel_top_uploads(channel: str, scan_latest: int = 100, top: int = 10) -> dict:
    """Show the most viewed videos among the latest uploads of a channel, with views, likes, comments and length. scan_latest: how many recent uploads to look at (1 to 500). top: how many to show (1 to 50). It does not rank all videos of the channel, only the ones scanned, and says so. Costs about 2 quota units per 100 videos scanned."""
    return channel_api.get_channel_top_uploads(channel, scan_latest, top)


@mcp.tool(annotations=READ_ONLY)
def get_video_chapters(video: str) -> dict:
    """Show the chapters (timestamps and titles) of a video, read from the timestamp list in its description. video can be a video ID or a link. Costs 1 quota unit."""
    return videos.get_video_chapters(video)


@mcp.tool(annotations=READ_ONLY)
def get_comments(comment_ids: list[str]) -> dict:
    """Look up up to 50 comments by their ids (from list_video_comments or list_channel_comments). Costs 1 quota unit."""
    return comments.get_comments(comment_ids)


@mcp.tool(annotations=READ_ONLY)
def parse_youtube_link(link: str) -> dict:
    """Tell what a YouTube link or ID points to (a video, channel or playlist) and give its ID. Uses no quota and makes no request to YouTube."""
    return links.parse_youtube_link(link)


@mcp.tool(annotations=READ_ONLY)
def get_quota_estimate() -> dict:
    """Show how many YouTube quota units this connector has used since it started, and the daily limit of 10,000 per key."""
    return client.get_quota_report()


def main():
    # Claude Desktop starts the server with --stdio
    # Without it, the server runs on port 8013 for the Inspector
    if "--stdio" in sys.argv:
        mcp.run(transport="stdio")
    else:
        mcp.run(transport="streamable-http", host="127.0.0.1", port=8013)


if __name__ == "__main__":
    main()
