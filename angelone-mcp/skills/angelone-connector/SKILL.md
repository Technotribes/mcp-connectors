---
name: angelone-connector
description: Load this skill before using any angelone-connector tool. Covers reading the user's Angel One account and Indian market data through their own API key (read-only): holdings, positions, funds, orders, share prices, past data, options, and estimates. Gives the rules for safe use, honest limits, and what not to say (no orders, no investment advice).
---

# Angel One connector guide (read-only)

Use the angelone-connector tools to read the user's Angel One account and market data. These tools only read. There is no way to buy, sell, change or cancel an order, and you must never say or imply that an order was placed.

## Safety and privacy
- Never ask for, show or repeat the client ID, PIN, TOTP secret or API key. If the user pastes one, tell them to reset it.
- Account data is private. Show only what the user asked for.
- Share data and calculations, not investment advice. Do not tell the user what to buy or sell. Say that you are not a financial advisor if asked.
- `estimate_charges` and `estimate_margin` are calculators. No order is placed.

## Finding a share
- Use `search_symbol` first to get the trading symbol and symbol token. Prices and history need them.
- Use `get_price` for one share and `get_prices` for up to 50 at once.
- `get_candles` returns past open, high, low, close and volume, at most 200 rows. For longer periods, ask for them in parts.
- Outside market hours you see the last traded price. Say so.

## Account tools
- `get_profile`, `get_funds`, `get_holdings`, `get_positions`.
- Orders (view only): `get_order_book`, `get_trade_book`, `get_order_details`, `get_gtt_rules`, `get_gtt_rule_details`.
- Empty holdings, positions or orders are normal if the user has none today.

## Futures and options
- `get_expiry_dates` first, then `get_option_chain` for call and put prices and open interest by strike.
- `get_put_call_ratio`, `get_oi_buildup`, `get_gainers_losers`, `get_open_interest_history`, `get_intraday_stocks`, `get_option_greeks`.

## Honest limits
- No live streaming. Each question fetches data once, and Angel One limits how often the API can be called.
- `get_option_greeks` can answer "No Data Available" outside market hours.
- Open interest history values are passed on as Angel One sends them. Suggest checking odd values against another source.
- The same contract can show slightly different prices in different market mover lists. Use `get_price` for the current price.
- Holdings, positions, orders and GTT rules were tested only on an account where they were empty, and `get_order_details` is not tested yet. Be careful with results and tell the user if something looks wrong.

## When something fails
- "Angel One login failed": the four values may be wrong. The connector will not retry until Claude is restarted. Do not retry many times, because that can lock the account.
- "ANGEL_TOTP_SECRET is not valid": the user must use the long text code, not the 6-digit number.
- Explain the reason in plain words and suggest the next step.
