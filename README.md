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

## Optional: install the skills

The connectors work without skills. A skill is an optional extra that teaches Claude how to use a connector's tools well and safely. Skills are free. Install the connector first (see One-click install above).

**Claude Desktop or claude.ai:** open **Settings > Plugins > Add > Add marketplace** and enter:

```
AkshitMunjal/mcp-connectors
```

Then install the plugin you want (Telegram, Discord or Angel One).

**Claude Code:**

```
/plugin marketplace add AkshitMunjal/mcp-connectors
```

```
/plugin install telegram-connector@akshit-mcp-connectors
```

Use `discord-connector` or `angelone-connector` in place of `telegram-connector` for the others.

## Safety

- Each connector runs on your own computer with your own bot or account keys. Keys stay in your Claude config and are never sent anywhere else by the connector.
- Never share or commit your keys. Each guide says where they go.
- Messages and content read from your accounts are treated as data, not as instructions.
- Tools that delete, ban or change things are marked as such, and the riskiest groups are off until you switch them on.

## Disclaimer

These are unofficial community projects. They are not made by, affiliated with or endorsed by Discord, Angel One or Telegram. The Angel One connector is read-only and is not financial advice.

## License

[MIT](LICENSE)
