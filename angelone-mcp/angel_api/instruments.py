"""Angel One's public instrument file: the list of futures and options contracts."""
from datetime import date, datetime

import httpx
from mcp.server.mcpserver.exceptions import ToolError

FILE_URL = "https://margincalculator.angelbroking.com/OpenAPI_File/files/OpenAPIScripMaster.json"
EXCHANGES = ["NFO", "BFO"]

# the file is large, so it is downloaded once a day and kept in memory only
cache = {"day": None, "contracts": []}


def download_file():
    try:
        response = httpx.get(FILE_URL, timeout=120, follow_redirects=True)
        response.raise_for_status()
        return response.json()
    except (httpx.HTTPError, ValueError):
        raise ToolError("Could not download Angel One's instrument file. Try again in a minute.")


def parse_expiry(text):
    try:
        return datetime.strptime(text, "%d%b%Y").date()
    except (TypeError, ValueError):
        return None


def load_contracts():
    if cache["day"] != date.today():
        contracts = []
        for row in download_file():
            expiry = parse_expiry(row.get("expiry"))
            if row.get("exch_seg") in EXCHANGES and expiry:
                row["expiry_date"] = expiry
                contracts.append(row)
        cache["contracts"] = contracts
        cache["day"] = date.today()
    return cache["contracts"]


def contracts_for(name, exchange):
    """All contracts of one underlying, such as NIFTY or SBIN, that have not expired."""
    exchange = exchange.strip().upper()
    if exchange not in EXCHANGES:
        raise ToolError("exchange must be NFO or BFO.")
    name = name.strip().upper()
    found = [
        row for row in load_contracts()
        if row["exch_seg"] == exchange and row.get("name") == name and row["expiry_date"] >= date.today()
    ]
    if not found:
        raise ToolError(f"No futures or options found for {name} on {exchange}.")
    return found


def expiry_text(day):
    return day.strftime("%d%b%Y").upper()


def get_expiry_dates(name, exchange="NFO"):
    contracts = contracts_for(name, exchange)
    options = sorted({row["expiry_date"] for row in contracts if row.get("instrumenttype", "").startswith("OPT")})
    futures = sorted({row["expiry_date"] for row in contracts if row.get("instrumenttype", "").startswith("FUT")})
    return {
        "name": name.strip().upper(),
        "option_expiries": [expiry_text(day) for day in options],
        "future_expiries": [expiry_text(day) for day in futures],
    }
