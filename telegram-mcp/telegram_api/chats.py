"""Information about the bot, chats and members."""

from telegram_api.access import check_chat
from telegram_api.client import call_telegram


def bot_info():
    return call_telegram("getMe")


def chat_info(chat_id):
    check_chat(chat_id)
    return call_telegram("getChat", {"chat_id": chat_id})


def chat_admins(chat_id):
    check_chat(chat_id)
    return call_telegram("getChatAdministrators", {"chat_id": chat_id})


def chat_member(chat_id, user_id):
    check_chat(chat_id)
    return call_telegram("getChatMember", {"chat_id": chat_id, "user_id": user_id})


def member_count(chat_id):
    check_chat(chat_id)
    return call_telegram("getChatMemberCount", {"chat_id": chat_id})


def user_photos(user_id, limit):
    params = {"user_id": user_id, "limit": max(1, min(limit, 100))}
    return call_telegram("getUserProfilePhotos", params)
