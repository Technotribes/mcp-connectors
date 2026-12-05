"""Market movers and market mood, from futures and options data."""
from mcp.server.mcpserver.exceptions import ToolError

from angel_api.client import get_data

BASE = "/rest/secure/angelbroking/marketData/v1"
MOVER_TYPES = ["PercPriceGainers", "PercPriceLosers", "PercOIGainers", "PercOILosers"]
BUILDUP_TYPES = ["Long Built Up", "Short Built Up", "Short Covering", "Long Unwinding"]
EXPIRY_TYPES = ["NEAR", "NEXT", "FAR"]


def pick(value, allowed, name):
    """Match the value against the allowed list, ignoring capital letters."""
    for option in allowed:
        if option.lower() == value.strip().lower():
            return option
    raise ToolError(f"{name} must be one of: {', '.join(allowed)}")


def get_gainers_losers(kind="PercPriceGainers", expiry="NEAR"):
    body = {
        "datatype": pick(kind, MOVER_TYPES, "kind"),
        "expirytype": pick(expiry, EXPIRY_TYPES, "expiry"),
    }
    return {"items": get_data(f"{BASE}/gainersLosers", body) or []}


def get_put_call_ratio(symbol=""):
    items = get_data(f"{BASE}/putCallRatio") or []
    if symbol.strip():
        wanted = symbol.strip().upper()
        items = [item for item in items if str(item.get("tradingSymbol", "")).startswith(wanted)]
    return {"total_found": len(items), "items": items[:50]}


def get_oi_buildup(kind="Long Built Up", expiry="NEAR"):
    body = {
        "datatype": pick(kind, BUILDUP_TYPES, "kind"),
        "expirytype": pick(expiry, EXPIRY_TYPES, "expiry"),
    }
    items = get_data(f"{BASE}/OIBuildup", body) or []
    return {"total_found": len(items), "items": items[:50]}
