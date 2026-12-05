"""Saves received messages on this computer, because bots cannot fetch old ones."""

import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from telegram_api.access import is_allowed
from telegram_api.client import read_token

COLUMNS = "chat_id, message_id, date, sender_id, sender, kind, text, file_id, file_name, reply_to"


def database_path():
    folder = Path(os.getenv("TELEGRAM_DATA_DIR") or Path.home() / ".telegram-mcp")
    folder.mkdir(parents=True, exist_ok=True)
    bot_id = read_token().split(":")[0]
    return folder / f"bot-{bot_id}.db"


@contextmanager
def open_database():
    database = sqlite3.connect(database_path(), timeout=10)
    database.row_factory = sqlite3.Row
    try:
        database.execute(
            f"CREATE TABLE IF NOT EXISTS messages ({COLUMNS}, PRIMARY KEY (chat_id, message_id))"
        )
        database.execute(
            "CREATE TABLE IF NOT EXISTS chats (chat_id PRIMARY KEY, type, title, username)"
        )
        database.execute("CREATE TABLE IF NOT EXISTS settings (name PRIMARY KEY, value)")
        yield database
        database.commit()
    finally:
        database.close()


def save_chat(database, chat):
    name = chat.get("title") or chat.get("first_name")
    database.execute(
        "INSERT OR REPLACE INTO chats VALUES (?, ?, ?, ?)",
        (chat["id"], chat["type"], name, chat.get("username")),
    )


def save_message(database, row):
    marks = ", ".join("?" * len(row))
    database.execute(
        f"INSERT OR REPLACE INTO messages ({COLUMNS}) VALUES ({marks})", list(row.values())
    )


def readable(row):
    message = {key: value for key, value in dict(row).items() if value is not None}
    message["date"] = datetime.fromtimestamp(message["date"]).strftime("%Y-%m-%d %H:%M")
    return message


def list_chats():
    with open_database() as database:
        rows = database.execute("SELECT * FROM chats ORDER BY title").fetchall()
    return [dict(row) for row in rows if is_allowed(row["chat_id"], row["username"])]


def find_messages(chat_id=None, words=None, limit=30):
    conditions = []
    values = []
    if chat_id is not None:
        conditions.append("chat_id = ?")
        values.append(chat_id)
    if words:
        safe = words.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        conditions.append("text LIKE ? ESCAPE '\\'")
        values.append(f"%{safe}%")

    query = "SELECT * FROM messages"
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY date DESC, message_id DESC"

    limit = max(1, min(limit, 200))
    found = []
    with open_database() as database:
        for row in database.execute(query, values):
            if is_allowed(row["chat_id"]):
                found.append(readable(row))
            if len(found) == limit:
                break
    return list(reversed(found))
