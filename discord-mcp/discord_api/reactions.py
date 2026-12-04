from urllib.parse import quote

from discord_api.client import put_to_discord


def add_reaction(channel_id, message_id, emoji):
    # an emoji must be encoded before it can go in a web address
    safe_emoji = quote(emoji, safe="")
    path = f"/channels/{channel_id}/messages/{message_id}/reactions/{safe_emoji}/@me"
    put_to_discord(path)

    return {"message_id": message_id, "emoji": emoji, "added": True}
