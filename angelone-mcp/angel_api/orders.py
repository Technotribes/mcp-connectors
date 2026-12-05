"""Order book, trade book, one order's details and saved GTT rules.

Reading only, nothing here places or changes an order.
"""
import re

from mcp.server.mcpserver.exceptions import ToolError

from angel_api.client import get_data

ORDER_BOOK_PATH = "/rest/secure/angelbroking/order/v1/getOrderBook"
TRADE_BOOK_PATH = "/rest/secure/angelbroking/order/v1/getTradeBook"
ORDER_DETAILS_PATH = "/rest/secure/angelbroking/order/v1/details/"
GTT_LIST_PATH = "/rest/secure/angelbroking/gtt/v1/ruleList"
GTT_DETAILS_PATH = "/rest/secure/angelbroking/gtt/v1/ruleDetails"
GTT_STATUSES = ["NEW", "ACTIVE", "CANCELLED", "SENTTOEXCHANGE", "FORALL"]


def get_order_book():
    orders = get_data(ORDER_BOOK_PATH) or []
    return {"count": len(orders), "orders": orders}


def get_trade_book():
    trades = get_data(TRADE_BOOK_PATH) or []
    return {"count": len(trades), "trades": trades}


def get_order_details(unique_order_id):
    order_id = unique_order_id.strip()
    # the ID becomes part of the web address, so allow only safe characters
    if not re.fullmatch(r"[A-Za-z0-9-]+", order_id):
        raise ToolError("Give the uniqueorderid shown by get_order_book.")
    return get_data(ORDER_DETAILS_PATH + order_id) or {}


def get_gtt_rules(status="FORALL", page=1):
    status = status.strip().upper()
    if status not in GTT_STATUSES:
        raise ToolError(f"status must be one of: {', '.join(GTT_STATUSES)}")
    body = {"status": [status], "page": page, "count": 10}
    rules = get_data(GTT_LIST_PATH, body) or []
    return {"page": page, "count": len(rules), "rules": rules}


def get_gtt_rule_details(rule_id):
    rule_id = rule_id.strip()
    if not rule_id.isdigit():
        raise ToolError("Give the rule id number shown by get_gtt_rules.")
    return get_data(GTT_DETAILS_PATH, {"id": rule_id}) or {}
