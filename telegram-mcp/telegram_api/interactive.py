"""Polls, locations, venues, contacts and dice."""

import json

from mcp.server.mcpserver.exceptions import ToolError

from telegram_api.access import check_chat
from telegram_api.client import call_telegram
from telegram_api.sending import post_message

DICE = ["🎲", "🎯", "🎳", "🏀", "⚽", "🎰"]
FOREVER = 0x7FFFFFFF


def send_poll(chat_id, question, options, anonymous=True, multiple_answers=False,
              correct_options=None, explanation=None, open_seconds=None, topic_id=None):
    if not 1 <= len(question) <= 300:
        raise ToolError("The question needs 1 to 300 characters.")
    if not 1 <= len(options) <= 12:
        raise ToolError("A poll takes up to 12 options and needs at least one.")
    if any(not 1 <= len(option) <= 100 for option in options):
        raise ToolError("Each option needs 1 to 100 characters.")

    params = {
        "question": question,
        "options": json.dumps([{"text": option} for option in options]),
        "is_anonymous": anonymous,
        "allows_multiple_answers": multiple_answers,
    }
    if correct_options:
        if any(not 1 <= number <= len(options) for number in correct_options):
            raise ToolError("correct_options are option numbers, starting at 1.")
        params["type"] = "quiz"
        params["correct_option_ids"] = json.dumps(sorted({number - 1 for number in correct_options}))
        if explanation:
            params["explanation"] = explanation
    elif explanation:
        raise ToolError("An explanation only works in a quiz. Also give correct_options.")
    if open_seconds:
        params["open_period"] = open_seconds
    return post_message("sendPoll", chat_id, params, topic_id)


def stop_poll(chat_id, message_id):
    check_chat(chat_id)
    poll = call_telegram("stopPoll", {"chat_id": chat_id, "message_id": message_id})
    return {
        "question": poll["question"],
        "total_voters": poll["total_voter_count"],
        "results": [{"option": o["text"], "votes": o["voter_count"]} for o in poll["options"]],
    }


def check_place(latitude, longitude):
    if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
        raise ToolError("Latitude must be -90 to 90 and longitude -180 to 180.")


def send_location(chat_id, latitude, longitude, live_seconds=None, topic_id=None):
    check_place(latitude, longitude)
    params = {"latitude": latitude, "longitude": longitude}
    if live_seconds:
        if live_seconds != FOREVER and not 60 <= live_seconds <= 86400:
            raise ToolError("live_seconds must be between 60 and 86400.")
        params["live_period"] = live_seconds
    return post_message("sendLocation", chat_id, params, topic_id)


def update_live_location(chat_id, message_id, latitude, longitude):
    check_place(latitude, longitude)
    params = {"message_id": message_id, "latitude": latitude, "longitude": longitude}
    return post_message("editMessageLiveLocation", chat_id, params)


def stop_live_location(chat_id, message_id):
    return post_message("stopMessageLiveLocation", chat_id, {"message_id": message_id})


def send_venue(chat_id, latitude, longitude, title, address, topic_id=None):
    check_place(latitude, longitude)
    params = {"latitude": latitude, "longitude": longitude, "title": title, "address": address}
    return post_message("sendVenue", chat_id, params, topic_id)


def send_contact(chat_id, phone_number, first_name, last_name=None, topic_id=None):
    params = {"phone_number": phone_number, "first_name": first_name}
    if last_name:
        params["last_name"] = last_name
    return post_message("sendContact", chat_id, params, topic_id)


def send_dice(chat_id, emoji="🎲", topic_id=None):
    if emoji not in DICE:
        raise ToolError("emoji must be one of: " + " ".join(DICE))
    return post_message("sendDice", chat_id, {"emoji": emoji}, topic_id)
