"""Holdings and positions."""
from angel_api.client import get_data

HOLDINGS_PATH = "/rest/secure/angelbroking/portfolio/v1/getAllHolding"
POSITIONS_PATH = "/rest/secure/angelbroking/order/v1/getPosition"


def get_holdings():
    data = get_data(HOLDINGS_PATH) or {}
    return {
        "holdings": data.get("holdings") or [],
        "total": data.get("totalholding") or {},
    }


def get_positions():
    positions = get_data(POSITIONS_PATH) or []
    return {"count": len(positions), "positions": positions}
