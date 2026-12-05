"""Share search, current price and past price data."""
from datetime import datetime, timedelta, timezone

from mcp.server.mcpserver.exceptions import ToolError

from angel_api.client import get_data

SEARCH_PATH = "/rest/secure/angelbroking/order/v1/searchScrip"
QUOTE_PATH = "/rest/secure/angelbroking/market/v1/quote/"
CANDLE_PATH = "/rest/secure/angelbroking/historical/v1/getCandleData"
EXCHANGES = ["NSE", "BSE", "NFO", "BFO", "CDS", "MCX"]
INTERVALS = [
    "ONE_MINUTE", "THREE_MINUTE", "FIVE_MINUTE", "TEN_MINUTE",
    "FIFTEEN_MINUTE", "THIRTY_MINUTE", "ONE_HOUR", "ONE_DAY",
]
INDIA_TIME = timezone(timedelta(hours=5, minutes=30))
MAX_CANDLES = 200
MAX_TOKENS = 50


def check_exchange(exchange):
    exchange = exchange.strip().upper()
    if exchange not in EXCHANGES:
        raise ToolError(f"exchange must be one of: {', '.join(EXCHANGES)}")
    return exchange


def history_body(symbol_token, exchange, interval, days):
    """Check the inputs and build the request for past data."""
    interval = interval.strip().upper()
    if interval not in INTERVALS:
        raise ToolError(f"interval must be one of: {', '.join(INTERVALS)}")
    if not 1 <= days <= 2000:
        raise ToolError("days must be between 1 and 2000.")
    end = datetime.now(INDIA_TIME)
    start = end - timedelta(days=days)
    return {
        "exchange": check_exchange(exchange),
        "symboltoken": symbol_token.strip(),
        "interval": interval,
        "fromdate": start.strftime("%Y-%m-%d 09:15"),
        "todate": end.strftime("%Y-%m-%d %H:%M"),
    }


def search_symbol(name, exchange="NSE"):
    if not name.strip():
        raise ToolError("Give a share name or symbol to search for.")
    body = {"exchange": check_exchange(exchange), "searchscrip": name.strip().upper()}
    matches = get_data(SEARCH_PATH, body) or []
    return {"count": len(matches), "matches": matches[:30]}


def get_price(symbol_token, exchange="NSE"):
    body = {"mode": "FULL", "exchangeTokens": {check_exchange(exchange): [symbol_token.strip()]}}
    data = get_data(QUOTE_PATH, body) or {}
    fetched = data.get("fetched") or []
    if not fetched:
        raise ToolError("No price found. Check symbol_token and exchange with search_symbol.")
    quote = dict(fetched[0])
    quote.pop("depth", None)  # the long list of waiting buy and sell orders
    return quote


def get_prices(symbol_tokens, exchange="NSE"):
    tokens = [token.strip() for token in symbol_tokens if token.strip()]
    if not 1 <= len(tokens) <= MAX_TOKENS:
        raise ToolError(f"Give between 1 and {MAX_TOKENS} symbol tokens.")
    body = {"mode": "OHLC", "exchangeTokens": {check_exchange(exchange): tokens}}
    data = get_data(QUOTE_PATH, body) or {}
    return {"prices": data.get("fetched") or [], "not_found": data.get("unfetched") or []}


def get_candles(symbol_token, exchange="NSE", interval="ONE_DAY", days=30):
    body = history_body(symbol_token, exchange, interval, days)
    rows = get_data(CANDLE_PATH, body) or []
    keys = ["time", "open", "high", "low", "close", "volume"]
    candles = [dict(zip(keys, row)) for row in rows[-MAX_CANDLES:]]
    return {"total_found": len(rows), "returned": len(candles), "candles": candles}
