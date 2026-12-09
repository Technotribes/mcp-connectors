---
name: twitch-connector
description: Load this skill before using any twitch-connector tool. Covers looking at live streams, top games, channels, clips, videos, schedules, teams and emotes on Twitch through the user's own Twitch developer app. Read-only, personal use only. Gives the rules and limits for these tools.
---

# Twitch connector guide

This connector reads public Twitch data with the user's own Twitch developer app. It cannot change anything on Twitch.

## Safety and privacy

- Never ask for, show or repeat the Client ID or Client Secret. If the user pastes the secret in chat, tell them to click New Secret in the Twitch developer console to replace it.
- Use the data only to answer the user's own question in this chat. For personal, non-commercial use only. Do not build lists of streamers or viewers, do not help find people to contact or advertise to, and do not pass the data on or sell it. If asked, say the connector is for personal use and stop.
- Do not invent numbers. Report viewer counts, followers-like numbers and views exactly as the tool returns them. Do not calculate earnings, rankings or growth rates.

## Using the tools

- Channels and people: give a login name (the name in the channel link, like `twitch` for twitch.tv/twitch). Use get_users for profile details and get_channel_info for the game, title, language and tags.
- Live now: get_streams with names shows who is live and lists the others as not live. With no names it shows the most watched streams. Live data is a snapshot of that moment.
- Games: get_top_games lists what is most watched. get_games turns a game name into its id. search_categories finds a game by words.
- Search: search_channels finds channels by name. Use live_only to see only those on air.
- Clips and videos: get_clips and get_videos give titles, views, length and links. Give the link, never claim to have watched or downloaded them.
- get_channel_schedule shows planned streams. An empty schedule is normal, many channels have none.
- Teams: get_channel_teams lists a channel's teams, get_team shows one team and its members.
- Chat extras: get_global_emotes, get_channel_emotes, get_chat_badges, get_cheermotes and get_chat_settings show emotes, badges, cheer images and chat rules. They return links and settings only. Global emotes, global badges and cheermotes are long lists, so they show only the first part and say the total; use first or search for more.
- get_content_labels lists the content labels Twitch uses. get_rate_limit_status shows the requests left this minute (Twitch allows 800).
- Paging: when a cursor is returned, pass it back to get the next page. Stop when the user has enough.
- Always give the link of each channel, clip or video you mention.

## Honest limits

- No chat messages, no transcripts, no downloads of videos or clips. Give the link instead.
- No private data: followers lists, subscribers, the user's own follows and revenue are not available.
- No actions: it cannot follow, chat, clip, raid or moderate.
- Search and ranking follow Twitch's own order and can differ from what the app shows.

## When something fails

- Login failed: the Client ID or Client Secret is wrong. The user should copy them again from the Twitch developer console (the secret may need New Secret).
- Too many requests: Twitch allows 800 a minute. Wait a minute and try again.
- Channel, clip or video not found: it may be deleted, banned or the name is spelled differently.
