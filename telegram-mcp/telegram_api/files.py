"""The one folder on this computer that the connector may send from and save to."""

import os
import re
from pathlib import Path

from mcp.server.mcpserver.exceptions import ToolError

MAX_UPLOAD = 50 * 1024 * 1024
MAX_PHOTO_UPLOAD = 10 * 1024 * 1024


def files_folder():
    setting = os.getenv("TELEGRAM_FILES_DIR", "").strip()
    folder = Path(setting) if setting else Path.home() / "TelegramFiles"
    folder.mkdir(parents=True, exist_ok=True)
    return folder.resolve()


def list_files():
    folder = files_folder()
    names = []
    for path in sorted(folder.rglob("*")):
        if path.is_file() and path.resolve().is_relative_to(folder):
            size = round(path.stat().st_size / 1024)
            names.append({"name": path.relative_to(folder).as_posix(), "size_kb": size})
    return {"folder": str(folder), "files": names[:200]}


def find_source(source, kind):
    """Decide what source is.

    Returns (text, None) for a web link or Telegram file id,
    or (None, path) for a file inside the files folder.
    """
    source = source.strip()
    if source.lower().startswith(("http://", "https://")):
        return source, None

    folder = files_folder()
    path = (folder / source).resolve()
    if not path.is_relative_to(folder):
        raise ToolError(f"Only files inside {folder} can be sent.")

    if path.is_file():
        limit = MAX_PHOTO_UPLOAD if kind == "photo" else MAX_UPLOAD
        if path.stat().st_size > limit:
            raise ToolError(f"{path.name} is too big. The limit is {limit // (1024 * 1024)} MB.")
        return None, path

    if re.fullmatch(r"[A-Za-z0-9_-]{20,}", source):
        return source, None  # a Telegram file id

    raise ToolError(f"There is no file called {source} in {folder}.")


def new_download_path(name):
    """A safe name in the downloads folder that does not overwrite anything."""
    folder = files_folder() / "downloads"
    folder.mkdir(exist_ok=True)
    safe = re.sub(r"[^A-Za-z0-9._ -]", "_", name).strip(" .") or "file"
    path = folder / safe
    number = 1
    while path.exists():
        path = folder / f"{Path(safe).stem}_{number}{Path(safe).suffix}"
        number += 1
    return path
