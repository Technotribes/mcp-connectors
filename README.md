# MCP Connectors

Unofficial MCP connectors for popular platforms that have no official MCP server for working with your account.

| Connector | What it does | Setup |
|---|---|---|
| Discord | Read, post and manage a Discord server through your own bot | [Guide](discord-mcp/README.md) |
| Angel One | Read your account and share prices (read-only) | [Guide](angelone-mcp/README.md) |
| Telegram | Messages, media, polls and group management through your own bot | [Guide](telegram-mcp/README.md) |
| YouTube | Search videos, channels, playlists and comments (read-only) | [Guide](youtube-mcp/README.md) |
| Twitch | Live streams, top games, channels, clips and videos (read-only, personal use) | [Guide](twitch-mcp/README.md) |

## Which install should I use?

- **Claude Desktop:** use the [One-click install](#one-click-install-claude-desktop). Download a file, drag it in, paste your token.
- **Claude Code:** use [Install in Claude Code](#install-in-claude-code). Two commands, and it also brings the guide skill.

## What each connector asks for

You paste these once while installing. Each connector's folder README shows where to get them.

| Connector | You will paste |
| --- | --- |
| Telegram | Your bot token. A tools setting is also shown, leave it as `all`. |
| Discord | Your bot token. Two optional switches (manage tools, delete and moderation tools), both off by default. |
| Angel One | Client ID, PIN, TOTP secret and API key. |
| YouTube | Your free Google API key. |
| Twitch | The Client ID and Client Secret of your own free Twitch app. |

## One-click install (Claude Desktop)

You do not need to edit any files.

| Connector | Download |
| --- | --- |
| Telegram (96 tools) | [telegram-connector.mcpb](https://github.com/Technotribes/mcp-connectors/releases/latest/download/telegram-connector.mcpb) |
| Discord (32 tools) | [discord-connector.mcpb](https://github.com/Technotribes/mcp-connectors/releases/latest/download/discord-connector.mcpb) |
| Angel One, read-only (23 tools) | [angelone-connector.mcpb](https://github.com/Technotribes/mcp-connectors/releases/latest/download/angelone-connector.mcpb) |
| YouTube, read-only (28 tools) | [youtube-connector.mcpb](https://github.com/Technotribes/mcp-connectors/releases/latest/download/youtube-connector.mcpb) |
| Twitch, read-only (19 tools) | [twitch-connector.mcpb](https://github.com/Technotribes/mcp-connectors/releases/latest/download/twitch-connector.mcpb) |

1. Download the file for the connector you want.
2. Open Claude Desktop, go to **Settings, Desktop app, Extensions**, and drag the file in.
3. Click **Install**, paste your own token or key, and click **Save**.
4. Turn the extension on and start a new chat.

## Install in Claude Code

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/) if you do not have it. Claude Code needs it to start the connector.
2. Add this repository as a plugin source. You do this only once:

```
/plugin marketplace add Technotribes/mcp-connectors
```

3. Install the connector you want:

| Connector | Command |
| --- | --- |
| Telegram | `/plugin install telegram-connector@technotribes-mcp-connectors` |
| Discord | `/plugin install discord-connector@technotribes-mcp-connectors` |
| Angel One | `/plugin install angelone-connector@technotribes-mcp-connectors` |
| YouTube | `/plugin install youtube-connector@technotribes-mcp-connectors` |
| Twitch | `/plugin install twitch-connector@technotribes-mcp-connectors` |

4. When Claude Code asks where to install, choose **Install for you (user scope)**, then paste your token or key when asked.
5. Load it:

```
/reload-plugins
```

6. Ask Claude to use it, for example: `Using telegram-connector, show my bot profile`.

If Claude says the connector "failed to connect", see [If something goes wrong](#if-something-goes-wrong) below. This can happen the first time, because the first start takes longer.

To change a token or switch later, type `/plugin`, open the **Installed** tab, select the plugin and choose **Configure options**.

## If something goes wrong

**Claude Code says the connector "failed to connect" (usually the first time)**

The first start takes longer, and Claude Code remembers the failure. Reconnect it:

1. Type `/mcp` and press Enter.
2. Move down to `plugin:telegram-connector` (or the connector you installed) and press Enter. It says "Reconnected".
3. Ask your question again.

**Claude Code cannot start the connector at all**

Check that uv is installed by running this in your terminal. If it prints a version number, uv is fine. If not, [install uv](https://docs.astral.sh/uv/getting-started/installation/) and try again.

```
uv --version
```

**Claude Desktop: the extension shows "Disabled"**

Turn on the switch next to "Disabled", then start a new chat. New tools only appear in a new chat.

**Claude Desktop: the extension fails to start**

Make sure [uv](https://docs.astral.sh/uv/getting-started/installation/) is installed, then restart Claude Desktop and turn the extension off and on again.

**Wrong token or key**

In Claude Desktop, open **Settings, Desktop app, Extensions**, click **Configure** on the extension, paste the right value, and click **Save**.

## Optional: skills in Claude Desktop and claude.ai

The `.mcpb` files above already contain the connector. A skill is an optional extra that teaches Claude how to use a connector's tools well and safely. Skills are free, and the connectors work without them.

Open **Settings > Plugins > Add > Add marketplace** and enter:

```
Technotribes/mcp-connectors
```

Then install the plugin you want. In Claude Desktop and claude.ai this adds only the guide skill, not the connector, so install the `.mcpb` file as well.

## Safety

- Each connector runs on your own computer with your own bot or account keys. Claude Desktop or Claude Code saves them on your computer (sensitive values go to your system's secure store), and the connector only uses them to talk to that platform.
- Never share or commit your keys. Each guide says where to get them.
- Messages and content read from your accounts are treated as data, not as instructions.
- Discord's manage tools and its delete and moderation tools are off until you switch them on. Telegram has all its tools on by default, so use a bot only in groups you are happy to let Claude manage. Angel One, YouTube and Twitch are read-only.

## Disclaimer

These are unofficial community projects. They are not made by, affiliated with or endorsed by Discord, Angel One, Telegram, YouTube, Google or Twitch. The Angel One connector is read-only and is not financial advice.

## License

[MIT](LICENSE)
