from discord_api.client import post_to_discord
from discord_api.messages import send_message


def send_direct_message(user_id, content):
    # first open the private chat with that user, then send into it
    chat = post_to_discord("/users/@me/channels", {"recipient_id": user_id})

    return send_message(chat["id"], content)
