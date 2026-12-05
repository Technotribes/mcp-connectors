"""Sending and downloading photos, videos, audio and other files."""

import json

import httpx
from mcp.server.mcpserver.exceptions import ToolError

from telegram_api import files, store
from telegram_api.access import check_chat
from telegram_api.client import API_ADDRESS, call_telegram, read_token
from telegram_api.sending import remember

MAX_DOWNLOAD = 20 * 1024 * 1024
MAX_CAPTION = 1024


def check_caption(caption):
    if caption and len(caption) > MAX_CAPTION:
        raise ToolError(f"The caption is too long. The limit is {MAX_CAPTION} characters.")


def send_media(method, chat_id, sources, caption=None, topic_id=None):
    """Send one message made of files.

    sources maps Telegram's field name to what the user gave, e.g. {"photo": "cat.jpg"}.
    """
    check_chat(chat_id)
    check_caption(caption)

    params = {"chat_id": chat_id}
    if caption:
        params["caption"] = caption
    if topic_id:
        params["message_thread_id"] = topic_id

    paths = {}
    for field, source in sources.items():
        text, path = files.find_source(source, field)
        if path:
            paths[field] = path
        else:
            params[field] = text

    opened = {}
    try:
        for field, path in paths.items():
            opened[field] = (path.name, path.open("rb"))
        message = call_telegram(method, params, files=opened or None)
    finally:
        for _name, handle in opened.values():
            handle.close()

    remember(message)
    return {"sent": True, "chat_id": message["chat"]["id"], "message_id": message["message_id"]}


def send_album(chat_id, items, caption=None, topic_id=None):
    check_chat(chat_id)
    check_caption(caption)
    if not 2 <= len(items) <= 10:
        raise ToolError("An album needs 2 to 10 files.")

    kinds = [item.get("type", "") for item in items]
    for kind in kinds:
        if kind not in ("photo", "video", "audio", "document"):
            raise ToolError('Each item needs "type": photo, video, audio or document.')
    for kind in ("audio", "document"):
        if kind in kinds and set(kinds) != {kind}:
            raise ToolError(f"Albums of type {kind} cannot be mixed with other types.")

    media = []
    paths = {}
    for number, item in enumerate(items):
        text, path = files.find_source(item.get("source", ""), item["type"])
        if path:
            paths[f"file{number}"] = path
            text = f"attach://file{number}"
        media.append({"type": item["type"], "media": text})
    if caption:
        media[0]["caption"] = caption

    params = {"chat_id": chat_id, "media": json.dumps(media)}
    if topic_id:
        params["message_thread_id"] = topic_id

    opened = {}
    try:
        for field, path in paths.items():
            opened[field] = (path.name, path.open("rb"))
        messages = call_telegram("sendMediaGroup", params, files=opened or None)
    finally:
        for _name, handle in opened.values():
            handle.close()

    for message in messages:
        remember(message)
    return {"sent": True, "message_ids": [message["message_id"] for message in messages]}


def find_attachment(chat_id, message_id):
    check_chat(chat_id)
    with store.open_database() as database:
        row = database.execute(
            "SELECT file_id, file_name, kind FROM messages WHERE chat_id = ? AND message_id = ?",
            (chat_id, message_id),
        ).fetchone()
    if not row or not row["file_id"]:
        raise ToolError("No saved file for that message. Run get_new_messages first.")
    return row


def fetch_file(file_id):
    """Download a file from Telegram. Returns its bytes and Telegram's file path."""
    info = call_telegram("getFile", {"file_id": file_id})
    if info.get("file_size", 0) > MAX_DOWNLOAD:
        raise ToolError("Bots can only download files up to 20 MB.")

    url = f"{API_ADDRESS}/file/bot{read_token()}/{info['file_path']}"
    try:
        response = httpx.get(url, timeout=120)
        response.raise_for_status()
    except httpx.HTTPError:
        # "from None" hides the original error, which contains the token.
        raise ToolError("Could not download the file from Telegram.") from None
    return response.content, info["file_path"]


def download_attachment(chat_id, message_id):
    row = find_attachment(chat_id, message_id)
    content, telegram_path = fetch_file(row["file_id"])
    name = row["file_name"] or f"{message_id}_{telegram_path.rsplit('/', 1)[-1]}"
    path = files.new_download_path(name)
    path.write_bytes(content)
    return {"saved_to": str(path), "size_kb": round(len(content) / 1024)}


def get_image(chat_id, message_id):
    row = find_attachment(chat_id, message_id)
    content, telegram_path = fetch_file(row["file_id"])
    ending = telegram_path.rsplit(".", 1)[-1].lower()
    formats = {"jpg": "jpeg", "jpeg": "jpeg", "png": "png", "webp": "webp", "gif": "gif"}
    if ending not in formats:
        raise ToolError("That file is not a picture. Use download_attachment instead.")
    return content, formats[ending]
