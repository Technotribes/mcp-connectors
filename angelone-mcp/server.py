import sys

from mcp.server.mcpserver import MCPServer

import server_instructions
from angel_api import (
    account, calculators, derivatives, instruments, market, option_chain, orders, portfolio, sentiment,
)
from tool_labels import READ_ONLY

mcp = MCPServer("angelone-connector", instructions=server_instructions.TEXT)


@mcp.tool(annotations=READ_ONLY)
def get_profile() -> dict:
    """Show the Angel One account holder's name, client ID, and enabled exchanges and products."""
    return account.get_profile()


@mcp.tool(annotations=READ_ONLY)
def get_funds() -> dict:
    """Show available cash and margin in the Angel One account. Amounts are in Indian rupees."""
    return account.get_funds()


@mcp.tool(annotations=READ_ONLY)
def get_holdings() -> dict:
    """Show shares held in the demat account, with buy price, current price and profit or loss, plus portfolio totals. Amounts are in Indian rupees."""
    return portfolio.get_holdings()


@mcp.tool(annotations=READ_ONLY)
def get_positions() -> dict:
    """Show today's trading positions (intraday and futures/options). An empty list means there are none."""
    return portfolio.get_positions()


@mcp.tool(annotations=READ_ONLY)
def get_order_book() -> dict:
    """Show today's orders and their status. This only reads, it cannot place or change orders."""
    return orders.get_order_book()


@mcp.tool(annotations=READ_ONLY)
def get_trade_book() -> dict:
    """Show today's executed trades."""
    return orders.get_trade_book()


@mcp.tool(annotations=READ_ONLY)
def search_symbol(name: str, exchange: str = "NSE") -> dict:
    """Find a share's trading symbol and symbol token by name, for example SBIN or RELIANCE. exchange: NSE, BSE, NFO, BFO, CDS or MCX."""
    return market.search_symbol(name, exchange)


@mcp.tool(annotations=READ_ONLY)
def get_price(symbol_token: str, exchange: str = "NSE") -> dict:
    """Get the latest price and day details of a share in Indian rupees. Get symbol_token from search_symbol."""
    return market.get_price(symbol_token, exchange)


@mcp.tool(annotations=READ_ONLY)
def get_candles(symbol_token: str, exchange: str = "NSE", interval: str = "ONE_DAY", days: int = 30) -> dict:
    """Get past price data (open, high, low, close, volume). Get symbol_token from search_symbol. interval: ONE_MINUTE, THREE_MINUTE, FIVE_MINUTE, TEN_MINUTE, FIFTEEN_MINUTE, THIRTY_MINUTE, ONE_HOUR or ONE_DAY. Returns at most the latest 200 rows."""
    return market.get_candles(symbol_token, exchange, interval, days)


@mcp.tool(annotations=READ_ONLY)
def get_prices(symbol_tokens: list[str], exchange: str = "NSE") -> dict:
    """Get the latest price, open, high, low and close of up to 50 shares at once. Get each symbol token from search_symbol."""
    return market.get_prices(symbol_tokens, exchange)


@mcp.tool(annotations=READ_ONLY)
def get_gainers_losers(kind: str = "PercPriceGainers", expiry: str = "NEAR") -> dict:
    """Top movers among futures contracts (not cash shares). kind: PercPriceGainers, PercPriceLosers, PercOIGainers or PercOILosers. expiry: NEAR, NEXT or FAR."""
    return sentiment.get_gainers_losers(kind, expiry)


@mcp.tool(annotations=READ_ONLY)
def get_put_call_ratio(symbol: str = "") -> dict:
    """Put call ratio from options data. Give a symbol such as NIFTY to filter."""
    return sentiment.get_put_call_ratio(symbol)


@mcp.tool(annotations=READ_ONLY)
def get_oi_buildup(kind: str = "Long Built Up", expiry: str = "NEAR") -> dict:
    """Futures open interest build up. kind: Long Built Up, Short Built Up, Short Covering or Long Unwinding. expiry: NEAR, NEXT or FAR."""
    return sentiment.get_oi_buildup(kind, expiry)


@mcp.tool(annotations=READ_ONLY)
def get_option_greeks(name: str, expiry_date: str) -> dict:
    """Delta, gamma, theta, vega and implied volatility of options. name is the underlying such as NIFTY or TCS. expiry_date looks like 31DEC2026."""
    return derivatives.get_option_greeks(name, expiry_date)


@mcp.tool(annotations=READ_ONLY)
def get_open_interest_history(symbol_token: str, exchange: str = "NFO", interval: str = "ONE_DAY", days: int = 30) -> dict:
    """Past open interest of a futures or options contract. Get symbol_token from search_symbol with exchange NFO. Same intervals as get_candles."""
    return derivatives.get_open_interest_history(symbol_token, exchange, interval, days)


@mcp.tool(annotations=READ_ONLY)
def get_intraday_stocks(exchange: str = "NSE", symbol: str = "") -> dict:
    """Shares allowed for intraday trading on NSE or BSE. Give a symbol to check one share. Returns at most 50."""
    return derivatives.get_intraday_stocks(exchange, symbol)


@mcp.tool(annotations=READ_ONLY)
def estimate_charges(symbol: str, symbol_token: str, quantity: int, price: float, side: str = "BUY", product: str = "DELIVERY", exchange: str = "NSE") -> dict:
    """Estimate brokerage and taxes for a possible trade. Calculation only, no order is placed. Get symbol and symbol_token from search_symbol. product: DELIVERY, INTRADAY, MARGIN or CARRYFORWARD."""
    return calculators.estimate_charges(symbol, symbol_token, quantity, price, side, product, exchange)


@mcp.tool(annotations=READ_ONLY)
def estimate_margin(symbol_token: str, quantity: int, price: float, side: str = "BUY", product: str = "INTRADAY", exchange: str = "NSE") -> dict:
    """Estimate the margin needed for a possible position. Calculation only, no order is placed. Use price 0 for a market price estimate."""
    return calculators.estimate_margin(symbol_token, quantity, price, side, product, exchange)


@mcp.tool(annotations=READ_ONLY)
def get_order_details(unique_order_id: str) -> dict:
    """Show one order in detail. Get uniqueorderid from get_order_book."""
    return orders.get_order_details(unique_order_id)


@mcp.tool(annotations=READ_ONLY)
def get_gtt_rules(status: str = "FORALL", page: int = 1) -> dict:
    """View saved GTT price trigger orders. Reading only. status: NEW, ACTIVE, CANCELLED, SENTTOEXCHANGE or FORALL."""
    return orders.get_gtt_rules(status, page)


@mcp.tool(annotations=READ_ONLY)
def get_expiry_dates(name: str, exchange: str = "NFO") -> dict:
    """Valid futures and options expiry dates for a name such as NIFTY or SBIN. exchange: NFO or BFO (use BFO for SENSEX). The first call of the day can take a minute."""
    return instruments.get_expiry_dates(name, exchange)


@mcp.tool(annotations=READ_ONLY)
def get_option_chain(name: str, expiry_date: str = "", exchange: str = "NFO", strikes_each_side: int = 5, center_strike: float = 0) -> dict:
    """Call and put prices, open interest and volume for strikes near the market. expiry_date looks like 29DEC2026, empty means the nearest expiry. exchange: NFO or BFO. strikes_each_side: 1 to 12. center_strike: leave 0 to centre on the futures price."""
    return option_chain.get_option_chain(name, expiry_date, exchange, strikes_each_side, center_strike)


@mcp.tool(annotations=READ_ONLY)
def get_gtt_rule_details(rule_id: str) -> dict:
    """View one saved GTT rule in detail. Reading only. Get the id from get_gtt_rules."""
    return orders.get_gtt_rule_details(rule_id)


def main():
    # Claude Desktop starts the server with --stdio
    # Without it, the server runs on port 8011 for the Inspector
    if "--stdio" in sys.argv:
        mcp.run(transport="stdio")
    else:
        mcp.run(transport="streamable-http", host="127.0.0.1", port=8011)


if __name__ == "__main__":
    main()
