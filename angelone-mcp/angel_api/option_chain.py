"""Option chain: call and put prices with open interest, strike by strike."""
import time

from mcp.server.mcpserver.exceptions import ToolError

from angel_api.client import get_data
from angel_api.instruments import contracts_for, expiry_text, parse_expiry
from angel_api.market import QUOTE_PATH


def quotes(exchange, mode, tokens):
    data = get_data(QUOTE_PATH, {"mode": mode, "exchangeTokens": {exchange: tokens}}) or {}
    return {str(item.get("symbolToken")): item for item in data.get("fetched") or []}


def futures_price(contracts, exchange, expiry):
    """Price of the nearest future, used to find the strikes close to the market."""
    futures = [
        row for row in contracts
        if row.get("instrumenttype", "").startswith("FUT") and row["expiry_date"] >= expiry
    ]
    if not futures:
        return None
    nearest = min(futures, key=lambda row: row["expiry_date"])
    quote = quotes(exchange, "LTP", [nearest["token"]]).get(nearest["token"], {})
    time.sleep(1.1)  # Angel One allows about one price request each second
    return quote.get("ltp")


def option_details(row, found):
    if not row:
        return None
    quote = found.get(row["token"], {})
    return {
        "symbol": row.get("symbol"),
        "symbol_token": row["token"],
        "price": quote.get("ltp"),
        "open_interest": quote.get("opnInterest"),
        "volume": quote.get("tradeVolume"),
    }


def get_option_chain(name, expiry_date="", exchange="NFO", strikes_each_side=5, center_strike=0):
    exchange = exchange.strip().upper()
    if not 1 <= strikes_each_side <= 12:
        raise ToolError("strikes_each_side must be between 1 and 12.")
    contracts = contracts_for(name, exchange)
    options = [row for row in contracts if row.get("instrumenttype", "").startswith("OPT")]
    if not options:
        raise ToolError("This name has no options.")

    if expiry_date.strip():
        expiry = parse_expiry(expiry_date.strip().upper())
    else:
        expiry = min(row["expiry_date"] for row in options)
    options = [row for row in options if row["expiry_date"] == expiry]
    if not options:
        raise ToolError("No options for that expiry. Use get_expiry_dates to see valid dates.")

    # the file stores strike prices multiplied by 100
    by_strike = {}
    for row in options:
        strike = float(row["strike"]) / 100
        side = "call" if row.get("symbol", "").endswith("CE") else "put"
        by_strike.setdefault(strike, {})[side] = row
    strikes = sorted(by_strike)

    center = center_strike or futures_price(contracts, exchange, expiry)
    if center:
        middle = min(range(len(strikes)), key=lambda i: abs(strikes[i] - center))
    else:
        middle = len(strikes) // 2
    chosen = strikes[max(0, middle - strikes_each_side): middle + strikes_each_side + 1]

    tokens = [row["token"] for strike in chosen for row in by_strike[strike].values()]
    found = quotes(exchange, "FULL", tokens)
    chain = [
        {
            "strike": strike,
            "call": option_details(by_strike[strike].get("call"), found),
            "put": option_details(by_strike[strike].get("put"), found),
        }
        for strike in chosen
    ]
    return {
        "name": name.strip().upper(),
        "expiry": expiry_text(expiry),
        "futures_price_used": center,
        "chain": chain,
    }
