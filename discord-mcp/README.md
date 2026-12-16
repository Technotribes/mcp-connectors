![Discord connector for Claude](assets/banner.png)

# Discord MCP Connector

An unofficial [MCP](https://modelcontextprotocol.io) connector that lets Claude work with your Discord server through your own bot. Ask in plain words, and Claude reads, posts and manages for you.

It runs on your computer. Your bot token stays with you.

> This project is not made or endorsed by Discord or Anthropic.

![Example requests and what Claude does](assets/demo.gif)

## Contents

- [What you can do](#what-you-can-do)
- [Before you start](#before-you-start)
- [One-click install](#one-click-install-easiest)
- [Manual setup](#setup)
- [Things to ask](#things-to-ask)
- [All tools](#all-tools)
- [Safety](#safety)
- [Updating](#updating)
- [Troubleshooting](#troubleshooting)
- [Limits](#limits)
- [Run from source](#run-from-source)

## What you can do

| Area | Examples |
|---|---|
| Catch up | Read and search messages, look at images |
| Take part | Send, reply, react, start threads, post files |
| Community | Polls, forum posts, events, invites, direct messages |
| Manage | Channels, roles, pins |
| Moderate | Delete messages and channels, timeout, kick, ban (off by default) |

## Before you start

You need:

| What | Why |
|---|---|
| [Claude Desktop](https://claude.ai/download) | Where you chat |
| [uv](https://docs.astral.sh/uv/getting-started/installation/) | Downloads and runs the connector |
| [Git](https://git-scm.com/downloads) | Used by uv to fetch the code |
| A Discord server you manage | Where the bot works |

Everything here is free. Setup has been tested on Windows. The steps for macOS and Linux follow the same pattern but are not yet tested.

If this repository is private, you also need to be added to it and be signed in to GitHub in Git.

## One-click install (easiest)

You need Claude Desktop. You do not need to edit any files or install Python.

1. Create your bot and invite it to your server. This is Step 2 and Step 3 in the manual setup below.
2. Download [discord-connector.mcpb](https://github.com/Technotribes/mcp-connectors/releases/latest/download/discord-connector.mcpb).
3. Open Claude Desktop, go to **Settings, Desktop app, Extensions**, and drag the file in.
4. Click **Install** and paste your bot token. The two switches are off by default:
   - **Switch on manage tools** lets Claude create and edit channels, roles and events.
   - **Switch on delete and moderation tools** lets Claude delete messages and time out, kick or ban members.
5. Click **Save**, turn the extension on, start a new chat, and ask: `List the channels in my server`.

Something not working? See [If something goes wrong](../README.md#if-something-goes-wrong) in the main README.

If you prefer to edit the config file yourself, use the manual setup below.

## Setup

### Step 1: Install uv

Windows:

```
winget install --id=astral-sh.uv -e
```

macOS:

```
brew install uv
```

Close the terminal, open a new one and check:

```
uv --version
```

### Step 2: Create your bot

1. Open the [Discord Developer Portal](https://discord.com/developers/applications).
2. Click **New Application**, give it a name and create it. This name is what people see in your server.
3. Open **Bot** in the left menu.
4. Under **Privileged Gateway Intents**, turn on **Server Members Intent** and **Message Content Intent**, then save.
5. Click **Reset Token** and copy the token. You need it in step 4.

Treat the token like a password. Anyone who has it can control your bot. Never share it, screenshot it or commit it.

### Step 3: Invite the bot to your server

On **General Information**, copy the **Application ID**. Pick one link below, replace `YOUR_APPLICATION_ID`, and open it in your browser.

Everyday tools only:

```
https://discord.com/oauth2/authorize?client_id=YOUR_APPLICATION_ID&scope=bot&permissions=2815059004853312
```

Everyday and manage tools:

```
https://discord.com/oauth2/authorize?client_id=YOUR_APPLICATION_ID&scope=bot&permissions=2832651459333201
```

Everything, including danger tools:

```
https://discord.com/oauth2/authorize?client_id=YOUR_APPLICATION_ID&scope=bot&permissions=2833750970969175
```

Choose your server and click **Authorize**. Start small. You can add permissions later in **Server Settings > Roles**.

| Level | Permissions it asks for |
|---|---|
| Everyday | View Channels, Send Messages, Send Messages in Threads, Create Public Threads, Read Message History, Add Reactions, Attach Files, Create Polls, Pin Messages |
| Manage adds | Manage Channels, Manage Roles, Create Invite, Create Events |
| Danger adds | Manage Messages, Kick Members, Ban Members, Timeout Members |

### Step 4: Add the connector to Claude

In Claude Desktop, open **Settings > Developer > Edit Config**. This opens `claude_desktop_config.json`.

| System | File location |
|---|---|
| Windows | `%APPDATA%\Claude\claude_desktop_config.json` |
| macOS | `~/Library/Application Support/Claude/claude_desktop_config.json` |

Make a copy of the file first. If it is empty, paste all of this:

```json
{
  "mcpServers": {
    "discord-connector": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/Technotribes/mcp-connectors@discord-v0.1.1#subdirectory=discord-mcp",
        "discord-mcp",
        "--stdio"
      ],
      "env": {
        "DISCORD_BOT_TOKEN": "your_token",
        "ENABLE_MANAGE_TOOLS": "false",
        "ENABLE_DANGER_TOOLS": "false"
      }
    }
  }
}
```

If you already have other servers, add only the `"discord-connector"` part inside your existing `"mcpServers"`, and put a comma between entries.

![What to change in the config](assets/config.png)

### Step 5: Restart and test

1. Quit Claude completely (on Windows: right-click the tray icon, then **Quit**).
2. Open Claude again. The first start takes a little longer while packages download.
3. In a new chat, ask:

```
Using discord-connector, list my servers
```

You should see your server's name.

## Things to ask

```
What did people say in #general today?
```

```
Search #general for "meeting"
```

```
Create a poll in #general: which day works? Monday, Tuesday, Wednesday
```

```
Describe the latest image in #general
```

```
Post a forum post titled "Release notes" in my forum
```

## All tools

**19 are always on, 7 more with manage tools, 6 more with danger tools (32 in total).**

### Everyday (always on)

| Tool | What it does |
|---|---|
| `list_servers` | Servers your bot has joined |
| `list_channels` | Text channels of a server |
| `list_members` | Members of a server |
| `list_roles` | Roles of a server |
| `read_messages` | Recent messages, with attachment links |
| `search_messages` | Find text in recent messages |
| `view_image` | Look at an image attached to a message |
| `send_message` | Post a message |
| `reply_to_message` | Reply to a message |
| `edit_message` | Edit a message the bot sent |
| `add_reaction` | React with an emoji |
| `create_thread` | Start a thread on a message |
| `pin_message` | Pin a message |
| `send_text_file` | Post a text file made from the text you give |
| `create_poll` | Create a poll |
| `list_events` | Scheduled events |
| `list_forum_channels` | Forum channels |
| `list_forum_posts` | Active posts in a forum |
| `create_forum_post` | Create a forum post |

### Manage (`ENABLE_MANAGE_TOOLS`)

| Tool | What it does |
|---|---|
| `create_channel` | Create a text channel |
| `edit_channel` | Rename a channel or change its topic |
| `add_role` | Give a member a role |
| `remove_role` | Take a role away |
| `create_event` | Create an event |
| `create_invite` | Create an invite link that expires |
| `send_direct_message` | Send a private message to one member |

### Danger (`ENABLE_DANGER_TOOLS`)

| Tool | What it does |
|---|---|
| `delete_message` | Delete a message for good |
| `delete_channel` | Delete a channel and its messages for good |
| `timeout_member` | Stop a member posting for a while (0 minutes removes it) |
| `kick_member` | Remove a member, who can rejoin with an invite |
| `ban_member` | Remove a member and block rejoining |
| `unban_member` | Lift a ban |

To switch a group on, set its value to `"true"` and restart Claude.

## Safety

- **Keep your token secret.** If it leaks, use **Reset Token** in the Developer Portal straight away.
- **Give the bot only what it needs.** Discord permissions are the real limit on what it can do.
- **Leave danger tools off** until you need them, then turn them off again.
- **Keep write and delete tools on "Needs approval"** in Claude, and use manual approval mode when danger tools are on. Automatic modes can run tools without asking you.
- **Messages are written by other people.** A message could contain text that tries to give Claude instructions. Read what Claude is about to do before you approve it.
- The bot does not ping `@everyone`, roles or users when it sends, replies, edits or creates a forum post. Direct messages and invites should only be used with people who expect them.

## Updating

The config above is pinned to a version (`@discord-v0.1.1`), so nothing changes without you. To update, change the version number to a newer one and restart Claude.

If you remove `@discord-v0.1.1`, you follow the latest code, which may include unfinished changes.

A new version may need new bot permissions. Add them in **Server Settings > Roles**.

## Troubleshooting

| What you see | What to do |
|---|---|
| Server shows **Failed** in Claude | Check that the JSON has all commas and brackets, and that `uv` and `git` are installed |
| `uvx` is not found | Run `where uvx` (Windows) or `which uvx` (macOS), and use that full path as `command` |
| Cannot download the code | Check your access to the repository and sign in to GitHub in Git |
| "Discord rejected the bot token" | Copy the token again, or reset it |
| "The bot does not have permission to do this" | Add the permission to the bot's role. For private channels, add the bot to the channel. For roles, the bot's role must be above the role it gives |
| "Server, channel or message not found" | Check the ID, and that the bot is in that server |
| Messages look empty or members are missing | Turn on both intents from step 2 |
| "Too many requests" | Wait a few seconds |
| New tools do not appear | Quit Claude completely and open it again |
| Direct message fails | That person may block messages from server members |

## Limits

- Claude acts only when you ask. The connector does not watch for new messages or join voice calls.
- Search looks at the latest 100 messages of a channel.
- Messages are limited to 2000 characters.
- `view_image` shows the first image of a message, up to 3 MB (PNG, JPEG, GIF or WebP).
- Polls take 2 to 10 answers and last up to 32 days.
- Invites last up to 7 days and up to 100 uses.
- Events are created with a written location, not a voice channel.
- Only active forum posts are listed.

## Run from source

For changing the code. You need Python 3.10 or newer.

```
git clone https://github.com/Technotribes/mcp-connectors.git
```

```
cd mcp-connectors\discord-mcp
```

```
python -m venv venv
```

```
venv\Scripts\activate
```

```
pip install -r requirements.txt
```

```
copy .env.example .env
```

Put your token in `.env`. Check it with:

```
python tests\check_token.py
```

Then point Claude at your folder (use your own path):

```json
"discord-connector": {
  "command": "C:\\mcp-connectors\\discord-mcp\\venv\\Scripts\\python.exe",
  "args": ["C:\\mcp-connectors\\discord-mcp\\server.py", "--stdio"]
}
```

To try the tools in the MCP Inspector instead, run `python server.py`, then in another terminal run `npx @modelcontextprotocol/inspector` and connect with Streamable HTTP to `http://127.0.0.1:8010/mcp`.

### Project layout

```
discord-mcp/
  server.py            starts the server, everyday tools
  extra_tools.py       search, edit, pin, file
  community_tools.py   polls, forums, events, invites, direct messages
  manage_tools.py      channels and roles
  danger_tools.py      delete and moderation
  tool_labels.py       read, write and destructive labels
  discord_api/         one file per area of the Discord API
```
