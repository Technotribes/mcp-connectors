---
name: youtube-connector
description: Load this skill before using any youtube-connector tool. Covers searching YouTube, looking at videos, channels, uploads, playlists and public comments, and listing popular videos, through the user's own Google API key. Read-only. Gives the quota rules and limits for these tools.
---

# YouTube connector guide

This connector reads public YouTube data with the user's own Google API key. It cannot change anything on YouTube.

## Safety and privacy

- Never ask for, show or repeat the API key. If the user pastes it in chat, tell them to delete it in Google Cloud and make a new one.
- Comments and channel details are public data written by other people. Do not collect them into profiles of private individuals.
- Do not invent numbers. Report views, likes, subscribers and counts exactly as the tool returns them. Do not calculate engagement scores, earnings or growth rates.

## Quota (the most important rule)

Each key has 10,000 units a day. YouTube charges per request:

| Tool | Cost |
| --- | --- |
| search_videos, find_live_streams | 100 units each |
| every other tool | about 1 unit |

- Use get_channel_uploads for "latest videos of a channel", not search_videos.
- Use get_videos when you already have video links or IDs. It takes up to 50 at once.
- Run search_videos or find_live_streams only when the user needs to find something new. Avoid many searches in a row.
- get_quota_estimate shows what was used since the connector started.

## Using the tools

- Channels: give a channel ID (starts with UC), an @handle or a channel link. To find a channel by name, use search_videos with kind channel.
- Videos: give a video ID or any YouTube link (watch, youtu.be, shorts).
- Paging: when next_page_token is returned, pass it as page_token to get the next page. Stop when the user has enough.
- Comments: list_video_comments gives top-level comments. reply_count shows how many replies; use get_comment_replies with the comment id. Owners can turn comments off.
- Most popular: list_video_categories gives category ids for a country, then list_most_popular can filter by one.
- Many channels at once: get_channels takes up to 50. Playlist details are in get_playlist; its videos are in get_playlist_items.
- list_channel_sections shows how a channel's home page is arranged. list_subscriptions works only if the owner made subscriptions public; if it says private, accept that.
- get_video_live_details shows scheduled time and viewers for streams; find them first with find_live_streams. get_video_extras gives license, privacy and topics. get_video_thumbnails and get_channel_branding return picture links only; give the links, never claim to have downloaded or looked at the pictures.
- list_channel_comments reads comments across a channel's videos; each comment has the video_id it was written on.
- list_regions and list_languages give the valid codes for region_code and language settings.
- For videos of a channel in a date range use list_channel_videos_between. For its most viewed recent videos use get_channel_top_uploads and say it ranks only the videos scanned, not the whole channel. Both are far cheaper than search.
- get_video_chapters reads the creator's timestamps from the description. If has_chapters is false, say the video has none.
- get_comments looks up comments by id. parse_youtube_link works out whether a link is a video, channel or playlist and costs nothing.
- Always give the link of each video or channel you mention.

## Honest limits

- No transcripts or captions. YouTube only allows those with the channel owner's login.
- No downloads of video, audio or thumbnails. Give the link instead.
- No private data: private videos, watch history, the user's own subscriptions and Analytics are not available.
- Hidden counts: some channels hide subscribers, and some videos hide likes. Say hidden, never zero.
- Search results are YouTube's own ranking and can differ from what the user sees in the app.

## When something fails

- Quota used up: it resets at midnight Pacific time (about 12:30 pm in India). Tell the user to wait.
- Key not valid or API not enabled: the user must check the key in Google Cloud and that YouTube Data API v3 is on.
- Video, playlist or channel not found: it may be private or deleted.
