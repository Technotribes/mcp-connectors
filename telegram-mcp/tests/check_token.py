"""Check that the bot token works. Prints the bot's name, never the token."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mcp.server.mcpserver.exceptions import ToolError

from telegram_api.client import call_telegram

try:
    bot = call_telegram("getMe")
except ToolError as error:
    print("Token check failed:", error)
    sys.exit(1)

print("Token works.")
print("Bot name:", bot["first_name"])
print("Username: @" + bot["username"])
print("Can read all group messages:", bot.get("can_read_all_group_messages", False))
