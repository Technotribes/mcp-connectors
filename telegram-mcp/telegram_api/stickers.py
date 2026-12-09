"""Sticker sets made and managed by the bot."""

import json
import re
from contextlib import ExitStack

from mcp.server.mcpserver.exceptions import ToolError

from telegram_api import files
from telegram_api.client import call_telegram

FORMATS = {".webp": "static", ".png": "static", ".tgs": "animated", ".webm": "video"}


def full_name(name):
    """Sticker set names must end with _by_<bot username>. Add it when missing."""
    suffix = "_by_" + call_telegram("getMe")["username"]
    name = name.strip()
    if not name.lower().endswith(suffix.lower()):
        name += suffix
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", name) or "__" in name or len(name) > 64:
        raise ToolError("Set names need English letters, digits and single underscores, and start with a letter.")
    return name


def check_emojis(emojis):
    if not 1 <= len(emojis) <= 20:
        raise ToolError("Give 1 to 20 emoji.")


def describe_file(source, kind, number, uploads):
    """Return the text Telegram needs for a file and the sticker format.

    Files from the files folder are uploaded; a Telegram file id is sent as it is.
    """
    text, path = files.find_source(source, "sticker")
    if not path:
        return text, "static"
    ending = path.suffix.lower()
    if ending not in FORMATS:
        raise ToolError("A sticker file must be .webp or .png (static), .tgs (animated) or .webm (video).")
    key = f"{kind}{number}"
    uploads[key] = path
    return f"attach://{key}", FORMATS[ending]


def input_sticker(source, emojis, keywords, uploads):
    check_emojis(emojis)
    text, sticker_format = describe_file(source, "sticker", 0, uploads)
    item = {"sticker": text, "format": sticker_format, "emoji_list": emojis}
    if keywords:
        item["keywords"] = keywords
    return item


def run(method, params, uploads=None):
    """Call Telegram, opening any files that must be uploaded."""
    with ExitStack() as stack:
        opened = {}
        for key, path in (uploads or {}).items():
            opened[key] = (path.name, stack.enter_context(path.open("rb")))
        return call_telegram(method, params, files=opened or None)


def get_set(name):
    result = call_telegram("getStickerSet", {"name": name})
    return {
        "name": result["name"],
        "title": result["title"],
        "type": result.get("sticker_type"),
        "stickers": [
            {"position": number, "sticker_id": item["file_id"], "emoji": item.get("emoji")}
            for number, item in enumerate(result["stickers"])
        ],
    }


def create_set(user_id, name, title, source, emojis, sticker_type="regular", keywords=None):
    if not 1 <= len(title) <= 64:
        raise ToolError("The title needs 1 to 64 characters.")
    uploads = {}
    sticker = input_sticker(source, emojis, keywords, uploads)
    params = {
        "user_id": user_id,
        "name": full_name(name),
        "title": title,
        "stickers": json.dumps([sticker]),
        "sticker_type": sticker_type,
    }
    run("createNewStickerSet", params, uploads)
    return {"done": True, "name": params["name"], "link": "https://t.me/addstickers/" + params["name"]}


def add_sticker(user_id, name, source, emojis, keywords=None):
    uploads = {}
    sticker = input_sticker(source, emojis, keywords, uploads)
    run("addStickerToSet", {"user_id": user_id, "name": full_name(name), "sticker": json.dumps(sticker)}, uploads)
    return {"done": True}


def replace_sticker(user_id, name, old_sticker_id, source, emojis):
    uploads = {}
    sticker = input_sticker(source, emojis, None, uploads)
    params = {
        "user_id": user_id,
        "name": full_name(name),
        "old_sticker": old_sticker_id,
        "sticker": json.dumps(sticker),
    }
    run("replaceStickerInSet", params, uploads)
    return {"done": True}


def delete_sticker(sticker_id):
    call_telegram("deleteStickerFromSet", {"sticker": sticker_id})
    return {"done": True}


def move_sticker(sticker_id, position):
    call_telegram("setStickerPositionInSet", {"sticker": sticker_id, "position": position})
    return {"done": True}


def set_emojis(sticker_id, emojis):
    check_emojis(emojis)
    call_telegram("setStickerEmojiList", {"sticker": sticker_id, "emoji_list": json.dumps(emojis)})
    return {"done": True}


def set_keywords(sticker_id, keywords):
    call_telegram("setStickerKeywords", {"sticker": sticker_id, "keywords": json.dumps(keywords)})
    return {"done": True}


def set_title(name, title):
    if not 1 <= len(title) <= 64:
        raise ToolError("The title needs 1 to 64 characters.")
    call_telegram("setStickerSetTitle", {"name": full_name(name), "title": title})
    return {"done": True}


def set_thumbnail(user_id, name, source):
    uploads = {}
    text, sticker_format = describe_file(source, "thumb", 0, uploads)
    params = {"user_id": user_id, "name": full_name(name), "format": sticker_format}
    params["thumbnail"] = text
    run("setStickerSetThumbnail", params, uploads)
    return {"done": True}


def delete_set(name):
    call_telegram("deleteStickerSet", {"name": full_name(name)})
    return {"done": True}
