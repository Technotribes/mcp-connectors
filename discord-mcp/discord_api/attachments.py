import httpx
from mcp.server.mcpserver.exceptions import ToolError

from discord_api.client import get_from_discord

IMAGE_TYPES = ["image/png", "image/jpeg", "image/gif", "image/webp"]

# bigger images are too heavy to send to Claude
MAX_IMAGE_BYTES = 3 * 1024 * 1024


def get_image(channel_id, message_id):
    # the link comes from Discord's own message, never from the user
    message = get_from_discord(f"/channels/{channel_id}/messages/{message_id}")

    for attachment in message.get("attachments", []):
        image_type = attachment.get("content_type")

        if image_type not in IMAGE_TYPES:
            continue

        if attachment["size"] > MAX_IMAGE_BYTES:
            raise ToolError("The image is bigger than 3 MB.")

        # the file link needs no bot token
        try:
            response = httpx.get(attachment["url"])
        except httpx.RequestError:
            raise ToolError("Could not download the image.")

        if response.status_code != 200:
            raise ToolError("Could not download the image.")

        image_format = image_type.split("/")[1]
        return response.content, image_format

    raise ToolError("This message has no image.")
