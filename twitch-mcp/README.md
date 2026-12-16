# Twitch MCP Connector (read-only)

Ask Claude about Twitch live streams, top games, channels, clips, videos and teams, in plain English.

This is an unofficial connector. It is not made or endorsed by Twitch. It runs on your own computer and uses your own free Twitch developer app. It is **read-only**: it cannot follow, chat, clip, ban or change anything on Twitch.

**For personal, non-commercial use only.** Twitch's developer terms limit how its data can be used and shared. Do not use this connector for marketing, advertising, finding people to contact, building lists of Twitch users, or selling or passing on the data.

## Contents

- [What you can do](#what-you-can-do)
- [Before you start](#before-you-start)
- [One-click install](#one-click-install-easiest)
- [Make your free Twitch app](#make-your-free-twitch-app)
- [Manual setup](#manual-setup)
- [All tools](#all-tools)
- [Safety and privacy](#safety-and-privacy)
- [Troubleshooting](#troubleshooting)
- [Limits](#limits)
- [Run from source](#run-from-source)

## What you can do

```
Who is live on Twitch right now? Show the top 5 streams with viewers
```

```
What are the most watched games on Twitch right now?
```

```
Is the channel shroud live? What game and title does it have?
```

```
Show the 5 most viewed clips of the channel twitch
```

```
Search Twitch for channels about chess that are live now
```

## Before you start

You need:

- A Twitch account with two-factor authentication turned on (Twitch requires it to make an app)
- [Claude Desktop](https://claude.ai/download)

## One-click install (easiest)

You need Claude Desktop. You do not need to edit any files or install Python.

1. Make your free Twitch app. See the next section. You will get a Client ID and a Client Secret.
2. Download [twitch-connector.mcpb](https://github.com/Technotribes/mcp-connectors/releases/latest/download/twitch-connector.mcpb).
3. Open Claude Desktop, go to **Settings, Desktop app, Extensions**, and drag the file in.
4. Click **Install** and paste your Client ID and Client Secret in the two boxes. They stay on your computer.
5. Click **Save**, turn the extension on, start a new chat, and ask: `Who are the top 3 live streams on Twitch right now?`

Something not working? See [If something goes wrong](../README.md#if-something-goes-wrong) in the main README.

## Make your free Twitch app

Each person makes their own app. Do not share your Client Secret with anyone.

1. Turn on two-factor authentication for your Twitch account: https://www.twitch.tv/settings/security
2. Open the developer console and click **Register Your Application**: https://dev.twitch.tv/console/apps
3. **Name:** any name that does not contain the word "Twitch" (for example `my-claude-connector`).
4. **OAuth Redirect URLs:** type `http://localhost` and click **Add**. The connector never uses it, the form just needs one.
5. **Category:** pick the one that fits best (for example **Application Integration**). **Client Type:** choose **Confidential**.
6. Click **Create**, then **Manage** on your new app.
7. Copy the **Client ID**. Click **New Secret** and copy the **Client Secret**. Twitch shows the secret only once.

## Manual setup

Use this if you do not want the one-click install. You need the Client ID and Client Secret from the section above.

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

### Step 2: Add the connector to Claude

Open the config file. On Windows:

```
notepad %APPDATA%\Claude\claude_desktop_config.json
```

On macOS the file is `~/Library/Application Support/Claude/claude_desktop_config.json`.

Add this inside `"mcpServers"` and put in your own values:

```json
"twitch-connector": {
  "command": "uvx",
  "args": [
    "--from",
    "git+https://github.com/Technotribes/mcp-connectors@twitch-v0.1.0#subdirectory=twitch-mcp",
    "twitch-mcp",
    "--stdio"
  ],
  "env": {
    "TWITCH_CLIENT_ID": "your_client_id",
    "TWITCH_CLIENT_SECRET": "your_client_secret"
  }
}
```

If other connectors are already there, separate the entries with a comma. Do not add spaces inside the long address.

### Step 3: Restart and test

1. Save the file.
2. Quit Claude from the system tray (closing the window is not enough) and open it again. The first start can take a minute while it downloads.
3. Start a new chat and ask:

```
Who are the top 3 live streams on Twitch right now?
```

## All tools

All 19 are read-only.

### Streams and games

| Tool | What it shows |
|---|---|
| `get_streams` | Who is live now: the most watched streams, or the ones you name, with title, game and viewers |
| `get_top_games` | The most watched games and categories right now |
| `get_games` | Look up games by name or id |
| `search_channels` | Find channels by name, optionally only live ones |
| `search_categories` | Find games and categories by words |

### Channels, clips and videos

| Tool | What it shows |
|---|---|
| `get_users` | Profile details of one or more users: name, description, type and join date |
| `get_channel_info` | Game, title, language, tags and content labels of channels |
| `get_clips` | Clips of a channel or game, with views and links |
| `get_videos` | Past broadcasts, highlights and uploads of a channel |
| `get_channel_schedule` | The planned streams of a channel |
| `get_team` | One team and its members |
| `get_channel_teams` | The teams a channel belongs to |

### Chat extras

| Tool | What it shows |
|---|---|
| `get_global_emotes` | The emotes everyone can use (first 50 by default, with a word search) |
| `get_channel_emotes` | The emotes of one channel |
| `get_chat_badges` | Chat badges, global or for one channel |
| `get_cheermotes` | The cheer images and their bit tiers |
| `get_chat_settings` | A channel's chat rules, like slow mode and followers-only |

### Labels and usage

| Tool | What it shows |
|---|---|
| `get_content_labels` | The content labels Twitch uses |
| `get_rate_limit_status` | How many requests are left this minute (Twitch allows 800) |

## Safety and privacy

- **The connector only reads public data.** It has no follow, chat, clip, ban or edit calls.
- **Your Client ID and Client Secret** are stored as plain text in the Claude config file, or inside Claude Desktop when you use the one-click install. Do not share them, do not put them in a screenshot, and never upload your config file. If the secret leaks, click **New Secret** in the Twitch developer console.
- The connector sends requests only to `twitch.tv` addresses. It stores nothing on disk and keeps no cache. The login token lives in memory only and is renewed automatically.
- Channel names, titles and clips returned by a tool become part of your Claude chat.
- This connector uses the Twitch API. By using it you agree to the [Twitch Developer Services Agreement](https://www.twitch.tv/p/legal/developer-agreement/). Twitch's data practices are in the [Twitch Privacy Notice](https://www.twitch.tv/p/legal/privacy-notice/).
- You can remove the connector's access at any time by deleting your app at https://dev.twitch.tv/console/apps.

## Troubleshooting

| Problem | What to do |
|---|---|
| Connector shows **Failed** or **Server disconnected** | Open Settings, find the connector and click **View logs**. |
| `TWITCH_CLIENT_ID is missing` | A box is empty. Fill in both boxes in the connector settings. |
| Login failed or `invalid client` | Copy the Client ID and Client Secret again. No spaces and no quotes. Click **New Secret** if you lost the secret. |
| Too many requests | Twitch allows 800 a minute. Wait one minute. |
| Changes not showing | Quit Claude from the system tray, not just the window. |

## Limits

- No chat messages, no transcripts and no downloads of videos or clips. The connector gives links instead.
- Only public data. Follower lists, subscribers, revenue and your own follows are not available.
- Live data is a snapshot of the moment you ask.
- Many channels have no schedule or team, so those lists can be empty.
- Tested on Windows. macOS and Linux steps are not tested yet.

## Run from source

```
git clone https://github.com/Technotribes/mcp-connectors
cd mcp-connectors/twitch-mcp
```

Copy `.env.example` to `.env` and fill in your Client ID and Client Secret. Git ignores `.env`.

Check that the login works:

```
uv run --no-project --with httpx==0.29.0 --with python-dotenv==1.2.4 python tests/check_login.py
```

Try every tool once with the real API (about 25 requests):

```
uv run --no-project --with mcp==2.3.0 --with httpx==0.29.0 --with python-dotenv==1.2.4 python tests/live_check.py
```

### Project layout

```
twitch-mcp/
  server.py              the tools Claude sees
  tool_labels.py         marks every tool as read-only
  server_instructions.py the short rules sent to Claude
  twitch_api/
    client.py            login token, sending requests, error messages
    formatting.py        reads names and ids, tidies text and links
    users.py             user profiles
    streams.py           live streams
    games.py             games and top games
    search.py            channel and category search
    channels.py          channel info and content labels
    clips.py             clips
    videos.py            videos
    schedule.py          channel schedules
    teams.py             teams
    chat.py              emotes, badges, cheermotes, chat settings
  tests/
    check_login.py       checks your Client ID and secret
    live_check.py        tries the tools once with the real API
```
