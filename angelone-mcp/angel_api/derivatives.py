"""Futures and options data, and the intraday share list."""
from datetime import datetime

from mcp.server.mcpserver.exceptions import ToolError

from angel_api.client import get_data
from angel_api.market import history_body

GREEKS_PATH = "/rest/secure/angelbroking/marketData/v1/optionGreek"
OI_PATH = "/rest/secure/angelbroking/historical/v1/getOIData"
INTRADAY_PATHS = {
    "NSE": "/rest/secure/angelbroking/marketData/v1/nseIntraday",
    "BSE": "/rest/secure/angelbroking/marketData/v1/bseIntraday",
}


def get_option_greeks(name, expiry_date):
    expiry = expiry_date.strip().upper()
    try:
        datetime.strptime(expiry, "%d%b%Y")
    except ValueError:
        raise ToolError("expiry_date must look like 31DEC2026.")
    body = {"name": name.strip().upper(), "expirydate": expiry}
    items = get_data(GREEKS_PATH, body) or []
    return {"total_found": len(items), "items": items[:200]}


def get_open_interest_history(symbol_token, exchange="NFO", interval="ONE_DAY", days=30):
    rows = get_data(OI_PATH, history_body(symbol_token, exchange, interval, days)) or []
    return {"total_found": len(rows), "rows": rows[-200:]}


def get_intraday_stocks(exchange="NSE", symbol=""):
    path = INTRADAY_PATHS.get(exchange.strip().upper())
    if not path:
        raise ToolError("exchange must be NSE or BSE.")
    items = get_data(path) or []
    if symbol.strip():
        wanted = symbol.strip().upper()
        items = [item for item in items if wanted in str(item).upper()]
    return {"total_found": len(items), "items": items[:50]}
