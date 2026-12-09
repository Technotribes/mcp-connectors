# Angel One MCP Connector (read-only)

Ask Claude about your Angel One account and share prices, in plain English.

This is an unofficial connector. It is not made or endorsed by Angel One. It runs on your own computer and uses your own SmartAPI key. It has **no tools to buy, sell, change or cancel orders**.

## Contents

- [What you can do](#what-you-can-do)
- [Before you start](#before-you-start)
- [One-click install](#one-click-install-easiest)
- [Manual setup](#setup)
- [All tools](#all-tools)
- [Safety and privacy](#safety-and-privacy)
- [Troubleshooting](#troubleshooting)
- [Limits](#limits)
- [Run from source](#run-from-source)

## What you can do

```
Show my Angel One holdings and today's positions
```

```
How much cash is available in my Angel One account?
```

```
Find SBIN on NSE and show its latest price
```

```
Show SBIN daily price data for the last 30 days
```

```
Show top futures price gainers and the NIFTY put call ratio
```

```
Estimate the charges for buying 10 SBIN shares at 1100 for delivery
```

## Before you start

You need:

- An Angel One demat account
- [Claude Desktop](https://claude.ai/download)
- [Git](https://git-scm.com/downloads)
- `uv` (installed in step 1)

## One-click install (easiest)

You need Claude Desktop. You do not need to edit any files or install Python.

1. Turn on TOTP and create a SmartAPI app. This is Step 2 and Step 3 in the manual setup below.
2. Download [angelone-connector.mcpb](https://github.com/AkshitMunjal/mcp-connectors/releases/latest/download/angelone-connector.mcpb).
3. Open Claude Desktop, go to **Settings, Desktop app, Extensions**, and drag the file in.
4. Click **Install** and fill in the four boxes: client ID, PIN, TOTP secret and SmartAPI key. They stay on your computer.
5. Click **Save**, turn the extension on, start a new chat, and ask: `Show my funds`.

Something not working? See [If something goes wrong](../README.md#if-something-goes-wrong) in the main README.

If you prefer to edit the config file yourself, use the manual setup below.

## Setup

You will collect four values:

| Name | What it is |
|---|---|
| `ANGEL_CLIENT_ID` | Your Angel One client ID |
| `ANGEL_PIN` | Your Angel One PIN |
| `ANGEL_TOTP_SECRET` | The long text code from step 2, not the 6-digit number |
| `ANGEL_API_KEY` | The key of your SmartAPI app from step 3 |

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

### Step 2: Enable TOTP

1. Open https://smartapi.angelone.in/enable-totp and log in.
2. Scan the QR code with an authenticator app, such as Google Authenticator.
3. Copy the **long text code** shown with the QR. This is `ANGEL_TOTP_SECRET`.

Keep it private. Anyone who has it can make your 6-digit codes.

### Step 3: Create a SmartAPI app

1. Open https://smartapi.angelone.in, log in and click **+ ADD APP**.
2. Fill in the form:

| Box | What to enter |
|---|---|
| App Name | any name without spaces, for example `AngelOneMCP` |
| Redirect URL | a web address you own, such as your GitHub profile. `localhost` and `127.0.0.1` are not allowed. This connector does not use it. |
| Post back URL | leave empty |
| Primary Static IP | your public IP. You can see it at https://api.ipify.org |
| Secondary Static IP | leave empty |

3. Read the declaration at the bottom of the form. Add the app only if you agree with it.
4. Copy the **API key**. This is `ANGEL_API_KEY`.

### Step 4: Add the connector to Claude

Open the config file. On Windows:

```
notepad %APPDATA%\Claude\claude_desktop_config.json
```

On macOS the file is `~/Library/Application Support/Claude/claude_desktop_config.json`.

Add this inside `"mcpServers"` and put in your own four values:

```json
"angelone-connector": {
  "command": "uvx",
  "args": [
    "--from",
    "git+https://github.com/AkshitMunjal/mcp-connectors@angelone-v0.1.1#subdirectory=angelone-mcp",
    "angelone-mcp",
    "--stdio"
  ],
  "env": {
    "ANGEL_CLIENT_ID": "your_client_id",
    "ANGEL_PIN": "your_pin",
    "ANGEL_TOTP_SECRET": "your_totp_secret",
    "ANGEL_API_KEY": "your_api_key"
  }
}
```

If other connectors are already there, separate the entries with a comma. Do not add spaces inside the long address.

### Step 5: Restart and test

1. Save the file.
2. Quit Claude from the system tray (closing the window is not enough) and open it again. The first start can take a minute while it downloads.
3. Start a new chat and ask:

```
Show my Angel One funds
```

## All tools

All 23 are read-only.

### Account and portfolio

| Tool | What it shows |
|---|---|
| `get_profile` | Name, client ID, enabled exchanges and products |
| `get_funds` | Available cash and margin |
| `get_holdings` | Shares you hold, with profit and loss and totals |
| `get_positions` | Today's intraday and F&O positions |

### Orders (view only)

| Tool | What it shows |
|---|---|
| `get_order_book` | Today's orders and their status |
| `get_trade_book` | Today's executed trades |
| `get_order_details` | One order in detail |
| `get_gtt_rules` | Your saved price trigger orders |
| `get_gtt_rule_details` | One saved rule in detail |

### Prices and history

| Tool | What it shows |
|---|---|
| `search_symbol` | Trading symbol and symbol token for a name |
| `get_price` | Latest price and day details of one share |
| `get_prices` | Prices of up to 50 shares at once |
| `get_candles` | Past open, high, low, close and volume (latest 200 rows at most) |

### Market movers, futures and options

| Tool | What it shows |
|---|---|
| `get_gainers_losers` | Top movers among futures contracts |
| `get_put_call_ratio` | Put call ratio |
| `get_oi_buildup` | Futures open interest build up |
| `get_option_greeks` | Delta, gamma, theta, vega and implied volatility |
| `get_open_interest_history` | Past open interest of a contract |
| `get_intraday_stocks` | Shares allowed for intraday trading |
| `get_expiry_dates` | Valid futures and options expiry dates |
| `get_option_chain` | Call and put prices and open interest by strike |

### Calculators (no order is placed)

| Tool | What it shows |
|---|---|
| `estimate_charges` | Brokerage and taxes for a possible trade |
| `estimate_margin` | Margin needed for a possible position |

## Safety and privacy

- **The connector only reads.** It contains no order placing, changing or cancelling calls.
- **Your four values are more powerful than the connector.** Together they can log in to your account through SmartAPI, which also offers trading. Never share them, never put them in a screenshot, and never upload your config file.
- The values are stored as plain text in the Claude config file on your computer. Use it only on a computer you trust.
- Account data returned by a tool becomes part of your Claude chat.
- For expiry dates and option chains it downloads Angel One's public instrument file (a large file, kept in memory only).
- The connector sends requests to Angel One, and to `api.ipify.org` to find your public IP, which Angel One asks for with each request.
- The login token is kept in memory only. It is not written to a file.
- After a refused login the connector does not try again until you restart Claude, to avoid repeated wrong attempts on your account.

## Troubleshooting

| Problem | What to do |
|---|---|
| Connector shows **Failed** or **Server disconnected** | Open Settings, find the connector and click **View logs**. |
| Log says a file or address cannot be found | Check the `args` for extra spaces. They can slip in while copying. |
| `Angel One login failed` | Check all four values, then quit and reopen Claude. Do not retry many times. |
| `ANGEL_TOTP_SECRET is not valid` | Use the long text code, not the 6-digit number. |
| `... is missing` | Add that name under `env` in the config. |
| Form says `Localhost is not allowed` | Use a public web address as the Redirect URL. |
| Changes not showing | Quit Claude from the system tray, not just the window. |
| Holdings or orders are empty | Normal if you have none today. |

## Limits

- No live streaming prices. Each question fetches the data once.
- Outside market hours you see the last traded price.
- Angel One limits how often the API can be called.
- Holdings, positions, orders, trades and GTT rules have so far been tested only on an account where they are empty.
- `get_order_details` is not tested yet, because it needs an existing order.
- `get_option_greeks` returned "No Data Available" on a weekend and is not yet confirmed to work.
- Open interest history showed an unusual pattern in one test. Values are passed on as Angel One sends them, so check them against another source.
- The same contract can show slightly different prices in different market mover lists. Use `get_price` for the current price.
- Tested on Windows. macOS and Linux steps are not tested yet.

## Run from source

```
git clone https://github.com/AkshitMunjal/mcp-connectors
cd mcp-connectors/angelone-mcp
```

Copy `.env.example` to `.env` and fill in your four values. Git ignores `.env`.

Check that the values can log in:

```
uv run --no-project --with httpx==0.29.0 --with python-dotenv==1.2.4 python tests/check_login.py
```

Use this entry in the Claude config, with your own folder path. No keys are needed in it, because the values come from `.env`:

```json
"angelone-connector": {
  "command": "uv",
  "args": ["run", "--no-project", "--with", "mcp==2.3.0", "--with", "httpx==0.29.0", "--with", "python-dotenv==1.2.4", "python", "C:\\path\\to\\mcp-connectors\\angelone-mcp\\server.py", "--stdio"]
}
```

### Project layout

```
angelone-mcp/
  server.py          the tools Claude sees
  tool_labels.py     marks every tool as read-only
  angel_api/
    client.py        login and sending requests
    account.py       profile and funds
    portfolio.py     holdings and positions
    orders.py        order books, order details, GTT rules
    instruments.py   futures and options contract list, expiry dates
    option_chain.py  option chain
    market.py        search, prices, past data
    sentiment.py     gainers, put call ratio, open interest build up
    derivatives.py   option greeks, open interest history, intraday list
    calculators.py   charge and margin estimates
  tests/
    check_login.py   checks your four values
```
