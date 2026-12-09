"""The bot's own profile: name, descriptions, commands, photo and default admin rights."""

import json
import re

from mcp.server.mcpserver.exceptions import ToolError

from telegram_api import files
from telegram_api.client import call_telegram
from telegram_api.moderation import ADMIN_RIGHTS


def with_language(language_code):
    return {"language_code": language_code} if language_code else {}


def get_profile(language_code=None):
    params = with_language(language_code)
    return {
        "name": call_telegram("getMyName", params)["name"],
        "description": call_telegram("getMyDescription", params)["description"],
        "short_description": call_telegram("getMyShortDescription", params)["short_description"],
        "commands": call_telegram("getMyCommands", params),
    }


def check_length(text, limit, what):
    if len(text) > limit:
        raise ToolError(f"The {what} can have up to {limit} characters.")


def set_name(name, language_code=None):
    check_length(name, 64, "name")
    call_telegram("setMyName", {"name": name, **with_language(language_code)})
    return {"done": True}


def set_description(description, language_code=None):
    check_length(description, 512, "description")
    call_telegram("setMyDescription", {"description": description, **with_language(language_code)})
    return {"done": True}


def set_short_description(short_description, language_code=None):
    check_length(short_description, 120, "short description")
    params = {"short_description": short_description, **with_language(language_code)}
    call_telegram("setMyShortDescription", params)
    return {"done": True}


def set_commands(commands, language_code=None):
    if len(commands) > 100:
        raise ToolError("A bot can have up to 100 commands.")
    for item in commands:
        if not re.fullmatch(r"[a-z0-9_]{1,32}", item.get("command", "")):
            raise ToolError("Each command needs lowercase letters, digits or underscores, 1 to 32 characters, no slash.")
        if not 1 <= len(item.get("description", "")) <= 256:
            raise ToolError('Each command needs a "description" of 1 to 256 characters.')
    clean = [{"command": item["command"], "description": item["description"]} for item in commands]
    call_telegram("setMyCommands", {"commands": json.dumps(clean), **with_language(language_code)})
    return {"done": True, "count": len(clean)}


def delete_commands(language_code=None):
    call_telegram("deleteMyCommands", with_language(language_code))
    return {"done": True}


def set_photo(file_name):
    text, path = files.find_source(file_name, "photo")
    if not path:
        raise ToolError("The profile photo must be a JPG file in the files folder.")
    photo = json.dumps({"type": "static", "photo": "attach://new_photo"})
    with path.open("rb") as handle:
        call_telegram("setMyProfilePhoto", {"photo": photo}, files={"new_photo": (path.name, handle)})
    return {"done": True}


def remove_photo():
    call_telegram("removeMyProfilePhoto")
    return {"done": True}


def set_default_admin_rights(rights, for_channels=False):
    unknown = [name for name in rights if name not in ADMIN_RIGHTS]
    if unknown:
        raise ToolError("Unknown right: " + ", ".join(unknown) + ". Use: " + ", ".join(ADMIN_RIGHTS))
    params = {"for_channels": for_channels}
    if rights:
        chosen = {f"can_{name}": True for name in rights}
        params["rights"] = json.dumps({"is_anonymous": False, **chosen})
    call_telegram("setMyDefaultAdministratorRights", params)
    return {"done": True}
