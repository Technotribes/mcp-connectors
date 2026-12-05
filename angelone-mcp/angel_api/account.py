"""Profile and funds."""
from angel_api.client import get_data

PROFILE_PATH = "/rest/secure/angelbroking/user/v1/getProfile"
FUNDS_PATH = "/rest/secure/angelbroking/user/v1/getRMS"


def get_profile():
    data = get_data(PROFILE_PATH) or {}
    # email and mobile number are left out on purpose
    return {
        "client_id": data.get("clientcode"),
        "name": data.get("name"),
        "exchanges": data.get("exchanges"),
        "products": data.get("products"),
        "last_login_time": data.get("lastlogintime"),
    }


def get_funds():
    return get_data(FUNDS_PATH) or {}
