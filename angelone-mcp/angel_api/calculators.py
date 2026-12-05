"""Charge and margin estimates. These only calculate, no order is placed."""
from mcp.server.mcpserver.exceptions import ToolError

from angel_api.client import get_data
from angel_api.market import check_exchange

CHARGES_PATH = "/rest/secure/angelbroking/brokerage/v1/estimateCharges"
MARGIN_PATH = "/rest/secure/angelbroking/margin/v1/batch"
PRODUCTS = ["DELIVERY", "INTRADAY", "MARGIN", "CARRYFORWARD"]


def check_trade(side, product, quantity, price):
    side = side.strip().upper()
    product = product.strip().upper()
    if side not in ("BUY", "SELL"):
        raise ToolError("side must be BUY or SELL.")
    if product not in PRODUCTS:
        raise ToolError(f"product must be one of: {', '.join(PRODUCTS)}")
    if quantity < 1 or price < 0:
        raise ToolError("quantity must be at least 1 and price cannot be negative.")
    return side, product


def estimate_charges(symbol, symbol_token, quantity, price, side="BUY", product="DELIVERY", exchange="NSE"):
    side, product = check_trade(side, product, quantity, price)
    trade = {
        "product_type": product,
        "transaction_type": side,
        "quantity": str(quantity),
        "price": str(price),
        "exchange": check_exchange(exchange),
        "symbol_name": symbol.strip().upper(),
        "token": symbol_token.strip(),
    }
    return get_data(CHARGES_PATH, {"orders": [trade]}) or {}


def estimate_margin(symbol_token, quantity, price, side="BUY", product="INTRADAY", exchange="NSE"):
    side, product = check_trade(side, product, quantity, price)
    position = {
        "exchange": check_exchange(exchange),
        "qty": quantity,
        "price": price,
        "productType": product,
        "token": symbol_token.strip(),
        "tradeType": side,
        "orderType": "LIMIT" if price > 0 else "MARKET",
    }
    return get_data(MARGIN_PATH, {"positions": [position]}) or {}
