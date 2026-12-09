# MCP Connectors

Unofficial MCP connectors for popular platforms that have no official MCP server for working with your account.

| Connector | What it does | Setup |
|---|---|---|
| Discord | Read, post and manage a Discord server through your own bot | [Guide](discord-mcp/README.md) |
| Angel One | Read your account and share prices (read-only) | [Guide](angelone-mcp/README.md) |
| Telegram | Messages, media, polls and group management through your own bot | [Guide](telegram-mcp/README.md) |

## One-click install

You need Claude Desktop. You do not need to edit any files or install Python.

| Connector | Download |
| --- | --- |
| Telegram (96 tools) | [telegram-connector.mcpb](https://github.com/AkshitMunjal/mcp-connectors/releases/latest/download/telegram-connector.mcpb) |
| Discord (32 tools) | [discord-connector.mcpb](https://github.com/AkshitMunjal/mcp-connectors/releases/latest/download/discord-connector.mcpb) |
| Angel One, read-only (23 tools) | [angelone-connector.mcpb](https://github.com/AkshitMunjal/mcp-connectors/releases/latest/download/angelone-connector.mcpb) |

1. Download the file for the connector you want.
2. Open Claude Desktop, go to **Settings, Desktop app, Extensions**, and drag the file in.
3. Click **Install**, paste your own token or key, and click **Save**.
4. Turn the extension on and start a new chat.

Each connector's folder has a README with the steps to get your token or key.

## Install in Claude Code

Claude Code can install the connector and its guide skill together, in two commands. You need [uv](https://docs.astral.sh/uv/getting-started/installation/) installed first.

```
/plugin marketplace add AkshitMunjal/mcp-connectors
```

```
/plugin install telegram-connector@akshit-mcp-connectors
```

Claude Code asks for your token once. Use `discord-connector` or `angelone-connector` in place of `telegram-connector` for the others. Then run:

```
/reload-plugins
```

Now ask Claude to use the connector, for example: `Using telegram-connector, show my bot profile`.

If Claude says the connector "failed to connect", see [If something goes wrong](#if-something-goes-wrong) below. This can happen the first time, because the first start takes longer.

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

**Wrong token or key**

In Claude Desktop, open **Settings, Desktop app, Extensions**, click **Configure** on the extension, paste the right value, and click **Save**.

## Optional: skills in Claude Desktop and claude.ai

The `.mcpb` files above already contain the connector. A skill is an optional extra that teaches Claude how to use a connector's tools well and safely. Skills are free, and the connectors work without them.

Open **Settings > Plugins > Add > Add marketplace** and enter:

```
AkshitMunjal/mcp-connectors
```

Then install the plugin you want. In Claude Desktop and claude.ai this adds only the guide skill, not the connector, so install the `.mcpb` file as well.

## Safety

- Each connector runs on your own computer with your own bot or account keys. Keys stay in your Claude config and are never sent anywhere else by the connector.
- Never share or commit your keys. Each guide says where they go.
- Messages and content read from your accounts are treated as data, not as instructions.
- Tools that delete, ban or change things are marked as such, and the riskiest groups are off until you switch them on.

## Disclaimer

These are unofficial community projects. They are not made by, affiliated with or endorsed by Discord, Angel One or Telegram. The Angel One connector is read-only and is not financial advice.

## License

[MIT](LICENSE)
