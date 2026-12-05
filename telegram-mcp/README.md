# Telegram MCP connector

Use a Telegram bot from Claude: read messages, send text, and send or receive photos, videos, voice, audio, documents, stickers and albums.

## What you can ask

- "Get my new Telegram messages"
- "Send report.pdf to MCP Test Group with the caption Weekly report"
- "Look at the last photo in the group and tell me what is in it"
- "Search saved messages for invoice"

## Setup

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. In Telegram, open **@BotFather**, send `/newbot` and copy the token.
3. To let the bot read all group messages, send `/setprivacy` to @BotFather, choose your bot and select **Disable**. Do this before adding the bot to a group.
4. Add the bot to your group.
5. In Claude desktop, open **Settings > Developer > Edit Config** and add:

```json
"telegram-connector": {
  "command": "uvx",
  "args": [
    "--refresh-package", "telegram-mcp",
    "--from",
    "git+https://github.com/AkshitMunjal/mcp-connectors#subdirectory=telegram-mcp",
    "telegram-mcp",
    "--stdio"
  ],
  "env": {
    "TELEGRAM_BOT_TOKEN": "your-token"
  }
}
```

6. Quit Claude completely and open it again.

### Optional settings (under `env`)

| Name | What it does |
|---|---|
| `TELEGRAM_ALLOWED_CHATS` | Comma separated chat ids the connector may use. Empty means all chats. |
| `TELEGRAM_FILES_DIR` | Folder for files to send and downloads. Default: `TelegramFiles` in your user folder. |
| `TELEGRAM_DATA_DIR` | Folder for saved messages. Default: `.telegram-mcp` in your user folder. |

## Tools

### Read
| Tool | What it does |
|---|---|
| get_bot_info | Bot name and abilities |
| get_new_messages | Collect and save new messages |
| list_known_chats | Chats the bot has heard from |
| get_saved_history | Latest saved messages of a chat |
| search_saved_messages | Search saved message text |
| get_chat | Chat details |
| get_chat_admins | Administrators |
| get_member | One member's status |
| get_member_count | Number of members |
| get_user_photos | A user's profile photos |

### Send text
| Tool | What it does |
|---|---|
| send_message | Send text |
| reply_to_message | Reply to a message |
| send_with_buttons | Text with link buttons |
| forward_messages | Forward to another chat |
| copy_messages | Copy without the forward label |
| send_typing | Show "typing..." |

### Media
| Tool | What it does |
|---|---|
| list_my_files | Files that can be sent |
| send_photo, send_video, send_video_note | Photo, video, round video |
| send_animation, send_audio, send_voice | GIF, music, voice message |
| send_document, send_sticker | Any file, sticker |
| send_album | 2 to 10 files together |
| send_live_photo | Picture with a short video |
| download_attachment | Save a received file |
| view_image | Let Claude look at a received picture |

### Polls, places and fun
| Tool | What it does |
|---|---|
| send_poll, stop_poll | Poll or quiz, and its final counts |
| send_location, update_live_location, stop_live_location | Map location, also live |
| send_venue | Named place with address |
| send_contact | Contact card |
| send_dice | Animated dice, darts and more |

### Edit, react and pin
| Tool | What it does |
|---|---|
| edit_message_text, edit_message_caption, edit_message_media, edit_message_buttons | Change a message the bot sent |
| react_to_message | Emoji reaction |
| pin_message, unpin_message, unpin_all_messages | Pins (needs the Pin messages right in groups) |

## Safety and privacy

- The connector runs on your computer with your own bot token. Never share or commit the token.
- From your computer, only files inside the files folder can be sent. Do not keep private documents there.
- Received messages are saved on your computer, in plain form, in the data folder.
- Messages are written by other people. Keep sending tools on "Needs approval" in Claude, especially if strangers can message your bot.
- Use a separate bot for this connector. Two programs reading the same bot at once will conflict.

## Limits

- Bots cannot fetch old chat history. Only messages collected by the connector can be searched.
- Telegram keeps waiting messages for about 24 hours.
- Bots can send files up to 50 MB (photos 10 MB) and download up to 20 MB.
- A file attached in the Claude chat cannot be sent. Put it in the files folder.
- Tried on Windows only.

## Run from source

Copy `.env.example` to `.env`, add your token, then:

```
uv run --no-project --with mcp==2.3.0 --with httpx==0.29.0 --with python-dotenv==1.2.4 python tests/check_token.py
```
