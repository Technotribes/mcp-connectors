from mcp.server.mcpserver.exceptions import ToolError

from discord_api.client import post_to_discord


def create_poll(channel_id, question, answers, hours=24, allow_multiple=False):
    if len(answers) < 2 or len(answers) > 10:
        raise ToolError("A poll needs 2 to 10 answers.")

    # Discord allows 1 hour to 32 days
    if hours < 1 or hours > 768:
        raise ToolError("Hours must be between 1 and 768 (32 days).")

    answer_list = []
    for answer in answers:
        answer_list.append({"poll_media": {"text": answer}})

    body = {
        "poll": {
            "question": {"text": question},
            "answers": answer_list,
            "duration": hours,
            "allow_multiselect": allow_multiple,
        }
    }
    message = post_to_discord(f"/channels/{channel_id}/messages", body)

    return {"message_id": message["id"], "question": question}
