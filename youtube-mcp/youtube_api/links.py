"""Work out what a YouTube link points to. Uses no quota."""
from urllib.parse import parse_qs

from mcp.server.mcpserver.exceptions import ToolError

from youtube_api.formatting import CHANNEL_ID_PATTERN, VIDEO_ID_PATTERN, channel_link, split_link, video_link
from youtube_api.playlists import PLAYLIST_ID_PATTERN


def parse_youtube_link(text):
    text = text.strip()
    if not text:
        raise ToolError("Give a YouTube link or an ID.")
    if CHANNEL_ID_PATTERN.match(text):
        return {"type": "channel", "channel_id": text, "link": channel_link(text)}
    if PLAYLIST_ID_PATTERN.match(text):
        return {"type": "playlist", "playlist_id": text, "link": f"https://www.youtube.com/playlist?list={text}"}
    if text.startswith("@"):
        return {"type": "channel", "handle": text, "link": f"https://www.youtube.com/{text}"}
    if VIDEO_ID_PATTERN.match(text):
        return {"type": "video", "video_id": text, "link": video_link(text)}

    host, parts, query = split_link(text)
    if not (host.endswith("youtube.com") or host == "youtu.be"):
        return {"type": "unknown", "note": "This is not a YouTube link."}
    values = parse_qs(query)
    playlist_id = values.get("list", [None])[0]
    video_id = values.get("v", [None])[0]
    if host == "youtu.be" and parts:
        video_id = parts[0]
    elif len(parts) > 1 and parts[0] in ("shorts", "embed", "live", "v"):
        video_id = parts[1]

    if video_id and VIDEO_ID_PATTERN.match(video_id):
        result = {"type": "video", "video_id": video_id, "link": video_link(video_id)}
        if playlist_id:
            result["also_in_playlist_id"] = playlist_id
        return result
    if playlist_id:
        return {"type": "playlist", "playlist_id": playlist_id, "link": f"https://www.youtube.com/playlist?list={playlist_id}"}
    if len(parts) > 1 and parts[0] == "channel" and CHANNEL_ID_PATTERN.match(parts[1]):
        return {"type": "channel", "channel_id": parts[1], "link": channel_link(parts[1])}
    if parts and parts[0].startswith("@"):
        return {"type": "channel", "handle": parts[0], "link": f"https://www.youtube.com/{parts[0]}"}
    return {"type": "unknown", "note": "Could not tell what this YouTube link points to."}
