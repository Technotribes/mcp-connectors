# YouTube MCP Connector (read-only)

Ask Claude about YouTube videos, channels, playlists and comments, in plain English.

This is an unofficial connector. It is not made or endorsed by YouTube or Google. It runs on your own computer and uses your own free Google API key. It is **read-only**: it cannot upload, comment, like, subscribe, edit or delete anything.

## Contents

- [What you can do](#what-you-can-do)
- [Before you start](#before-you-start)
- [One-click install](#one-click-install-easiest)
- [Manual setup](#setup)
- [All tools](#all-tools)
- [Quota](#quota)
- [Safety and privacy](#safety-and-privacy)
- [Troubleshooting](#troubleshooting)
- [Limits](#limits)
- [Run from source](#run-from-source)

## What you can do

```
Show the latest 5 videos of the @Google channel with their views
```

```
Search YouTube for "python tutorial for beginners" and give me the top 5 videos
```

```
Show the top comments on https://youtu.be/jNQXAC9IVRw
```

```
What are the most popular videos in India right now?
```

```
List the playlists of the @Google channel
```

## Before you start

You need:

- A Google account
- [Claude Desktop](https://claude.ai/download)
- `uv` (installed in step 1 of the manual setup, or already there if you use the one-click install)

## One-click install (easiest)

You need Claude Desktop. You do not need to edit any files or install Python.

1. Make a free API key. This is Step 2 in the manual setup below.
2. Download [youtube-connector.mcpb](https://github.com/Technotribes/mcp-connectors/releases/latest/download/youtube-connector.mcpb).
3. Open Claude Desktop, go to **Settings, Desktop app, Extensions**, and drag the file in.
4. Click **Install** and paste your API key in the box. It stays on your computer.
5. Click **Save**, turn the extension on, start a new chat, and ask: `Show the latest 3 videos of @Google`.

Something not working? See [If something goes wrong](../README.md#if-something-goes-wrong) in the main README.

## Setup

You need one value:

| Name | What it is |
|---|---|
| `YOUTUBE_API_KEY` | A Google API key with YouTube Data API v3 turned on |

### Step 1: Install uv

Windows:

```
winget install --id=astral-sh.uv -e
```

macOS and Linux: see the [uv install guide](https://docs.astral.sh/uv/getting-started/installation/).

Close the terminal, open it again and check:

```
uv --version
```

### Step 2: Make a free API key

1. Open https://console.cloud.google.com/projectcreate, name the project (for example `mcp-youtube`) and click **Create**.
2. Open https://console.cloud.google.com/apis/library/youtube.googleapis.com and click **Enable**.
3. Open https://console.cloud.google.com/apis/credentials, click **Create credentials**, then **API key**.
4. Under **API restrictions**, choose **Restrict key** and tick only **YouTube Data API v3**. Leave Application restrictions as **None**. Click **Create**.
5. Copy the key. This is `YOUTUBE_API_KEY`. Google shows it again later in the same Credentials page.

You do not need the OAuth consent screen for this connector. The key is free.

### Step 3: Add the connector to Claude

Open the config file. On Windows:

```
notepad %APPDATA%\Claude\claude_desktop_config.json
```

On macOS the file is `~/Library/Application Support/Claude/claude_desktop_config.json`.

Add this inside `"mcpServers"` and put in your own key:

```json
"youtube-connector": {
  "command": "uvx",
  "args": [
    "--from",
    "git+https://github.com/Technotribes/mcp-connectors@youtube-v0.2.0#subdirectory=youtube-mcp",
    "youtube-mcp",
    "--stdio"
  ],
  "env": {
    "YOUTUBE_API_KEY": "your_api_key"
  }
}
```

If other connectors are already there, separate the entries with a comma. Do not add spaces inside the long address.

### Step 4: Restart and test

1. Save the file.
2. Quit Claude from the system tray (closing the window is not enough) and open it again. The first start can take a minute while it downloads.
3. Start a new chat and ask:

```
Show the latest 3 videos of @Google
```

## All tools

All 28 are read-only.

### Search and videos

| Tool | What it shows |
|---|---|
| `search_videos` | Search videos, channels or playlists, with filters for date, country, language and length. Costs 100 quota units. |
| `get_video_chapters` | The chapters and timestamps of a video, read from its description |
| `get_video_extras` | Privacy, license, embeddable, made for kids, language, topics and recording date |
| `get_video_live_details` | For streams: scheduled start, actual start and end, and viewers watching now |
| `get_video_thumbnails` | Links to a video's thumbnail pictures (links only) |
| `get_videos` | Title, channel, date, length, views, likes, comment count, description and tags of up to 50 videos |
| `list_most_popular` | The videos that are most popular right now in a country, optionally in one category |
| `list_video_categories` | The video categories of a country, with their ids |
| `find_live_streams` | Live streams on air now, or scheduled ones. Costs 100 quota units. |

### Channels and playlists

| Tool | What it shows |
|---|---|
| `get_channel` | Name, handle, description, country, subscribers, video count and total views |
| `list_channel_videos_between` | A channel's uploads between two dates (about 1 quota unit per 50 videos) |
| `get_channel_top_uploads` | The most viewed videos among a channel's latest uploads |
| `get_channel_branding` | Keywords, avatar and banner links, trailer video, topics and kids setting |
| `get_channels` | The same details for up to 50 channels at once |
| `get_channel_uploads` | The latest videos of a channel, newest first, optionally with views and likes |
| `list_channel_playlists` | The public playlists of a channel |
| `get_playlist` | Title, description, owner and video count of one playlist |
| `get_playlist_items` | The videos inside a playlist |
| `list_channel_sections` | The shelves on a channel's home page |
| `list_subscriptions` | The channels that a channel subscribes to, when the owner made them public |

### Comments

| Tool | What it shows |
|---|---|
| `get_comments` | Look up specific comments by id |
| `list_channel_comments` | Public comments across all videos of a channel, with word search |
| `list_video_comments` | Public top-level comments of a video, top or newest, with optional word search |
| `get_comment_replies` | The replies to one comment |

### Codes and usage

| Tool | What it shows |
|---|---|
| `parse_youtube_link` | Tells whether a link is a video, channel or playlist and gives its ID (no quota) |
| `list_regions` | The country codes YouTube supports |
| `list_languages` | The language codes YouTube supports |
| `get_quota_estimate` | How many quota units this connector has used since it started |

## Quota

Google gives each key 10,000 units a day, free. A search costs 100 units. Every other tool costs about 1 unit. That is about 100 searches a day, or thousands of other lookups. For "latest videos of a channel", the connector uses the channel's uploads list instead of search, which is about 100 times cheaper. The quota resets at midnight Pacific time (about 12:30 pm in India).

## Safety and privacy

- **The connector only reads public data.** It has no upload, comment, like, subscribe, edit or delete calls.
- **Your API key** is stored as plain text in the Claude config file (or in Claude Desktop when you use the one-click install). Do not share it, do not put it in a screenshot, and never upload your config file. If it leaks, delete it in Google Cloud and make a new one.
- The key is sent to Google in a request header, never in a web address.
- The connector sends requests only to `googleapis.com`. It stores nothing on disk and keeps no cache. The quota counter lives in memory only.
- Video details, comments and channel data returned by a tool become part of your Claude chat. Comments are written by other people, so use them with care.
- This connector uses YouTube API Services. By using it you agree to the [YouTube Terms of Service](https://www.youtube.com/t/terms). Google's data practices are described in the [Google Privacy Policy](https://policies.google.com/privacy).
- You can remove this connector's access to your Google Cloud project at any time by deleting the API key at https://console.cloud.google.com/apis/credentials.

## Troubleshooting

| Problem | What to do |
|---|---|
| Connector shows **Failed** or **Server disconnected** | Open Settings, find the connector and click **View logs**. |
| `YOUTUBE_API_KEY is missing` | The key box is empty. Add the key in the connector settings. |
| `API key is not valid` | Copy the key again. It has no spaces and no quotes. |
| `YouTube Data API v3 is not turned on` | Click **Enable** on the API page (Step 2.2), wait a minute and try again. |
| `This key is restricted` | In Google Cloud, edit the key: allow YouTube Data API v3 and set Application restrictions to None. |
| `Daily quota used up` | Wait until it resets at midnight Pacific time. Avoid many searches. |
| Changes not showing | Quit Claude from the system tray, not just the window. |

## Limits

- No transcripts or captions. YouTube only allows those with the channel owner's login.
- No downloads of video, audio or thumbnails. The connector gives links instead.
- Only public data. Private videos, watch history, your subscriptions and YouTube Analytics are not available.
- Subscription lists are visible only when the channel owner made them public.
- Some channels hide their subscriber count and some videos hide likes. These show as hidden, not zero.
- Comments can be turned off by the video owner.
- No live streaming data. Each question fetches the data once.
- Search results are YouTube's own ranking and can differ from what you see in the YouTube app.
- Tested on Windows. macOS and Linux steps are not tested yet.

## Run from source

```
git clone https://github.com/Technotribes/mcp-connectors
cd mcp-connectors/youtube-mcp
```

Copy `.env.example` to `.env` and fill in your key. Git ignores `.env`.

Check that the key works:

```
uv run --no-project --with httpx==0.29.0 --with python-dotenv==1.2.4 python tests/check_key.py
```

Try every tool once with the real API (about 245 quota units):

```
uv run --no-project --with mcp==2.3.0 --with httpx==0.29.0 --with python-dotenv==1.2.4 python tests/live_check.py
```

Use this entry in the Claude config, with your own folder path. No key is needed in it, because the key comes from `.env`:

```json
"youtube-connector": {
  "command": "uv",
  "args": ["run", "--no-project", "--with", "mcp==2.3.0", "--with", "httpx==0.29.0", "--with", "python-dotenv==1.2.4", "python", "C:\\path\\to\\mcp-connectors\\youtube-mcp\\server.py", "--stdio"]
}
```

### Project layout

```
youtube-mcp/
  server.py              the tools Claude sees
  tool_labels.py         marks every tool as read-only
  server_instructions.py the short rules sent to Claude
  youtube_api/
    client.py            sending requests, error messages, quota counter
    formatting.py        reads links and IDs, tidies numbers and lengths
    search.py            search
    videos.py            video details
    channels.py          channel details and latest uploads
    playlists.py         playlists and their videos
    links.py             works out what a link points to
    comments.py          comments and replies
    charts.py            categories and most popular
  tests/
    check_key.py         checks your key
    live_check.py        tries the tools once with the real API
```
