"""Switches on the tool groups that are off by default."""

import os

import group_tools
import moderation_tools
import profile_tools
import sticker_tools
import topic_tools

GROUPS = {"manage": group_tools, "topics": topic_tools, "moderation": moderation_tools,
          "profile": profile_tools, "stickers": sticker_tools}


def register(mcp):
    """Read TELEGRAM_EXTRA_TOOLS, for example "manage,topics" or "all"."""
    setting = os.getenv("TELEGRAM_EXTRA_TOOLS", "")
    wanted = {item.strip().lower() for item in setting.split(",")}
    for name, module in GROUPS.items():
        if name in wanted or "all" in wanted:
            module.register(mcp)
