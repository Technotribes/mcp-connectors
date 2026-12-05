"""Tools for photos, videos, audio, documents and other files."""

from mcp.server.mcpserver import Image

from telegram_api import files, media
from tool_labels import READ_ONLY, WRITE


def register(mcp):

    @mcp.tool(annotations=READ_ONLY)
    def list_my_files() -> dict:
        """List the files in the Telegram files folder. Only these can be sent from this computer."""
        return files.list_files()

    @mcp.tool(annotations=WRITE)
    def send_photo(chat_id: int | str, source: str, caption: str | None = None, topic_id: int | None = None) -> dict:
        """Send a photo (up to 10 MB).

        source: a file name in the files folder, a web link, or a Telegram file id.
        """
        return media.send_media("sendPhoto", chat_id, {"photo": source}, caption, topic_id)

    @mcp.tool(annotations=WRITE)
    def send_video(chat_id: int | str, source: str, caption: str | None = None, topic_id: int | None = None) -> dict:
        """Send a video, ideally MP4 (up to 50 MB).

        source: a file name in the files folder, a web link, or a Telegram file id.
        """
        return media.send_media("sendVideo", chat_id, {"video": source}, caption, topic_id)

    @mcp.tool(annotations=WRITE)
    def send_video_note(chat_id: int | str, source: str, topic_id: int | None = None) -> dict:
        """Send a round video message. Needs a short square MP4; web links do not work.

        source: a file name in the files folder, a web link, or a Telegram file id.
        """
        return media.send_media("sendVideoNote", chat_id, {"video_note": source}, None, topic_id)

    @mcp.tool(annotations=WRITE)
    def send_animation(chat_id: int | str, source: str, caption: str | None = None, topic_id: int | None = None) -> dict:
        """Send a GIF or silent MP4 animation.

        source: a file name in the files folder, a web link, or a Telegram file id.
        """
        return media.send_media("sendAnimation", chat_id, {"animation": source}, caption, topic_id)

    @mcp.tool(annotations=WRITE)
    def send_audio(chat_id: int | str, source: str, caption: str | None = None, topic_id: int | None = None) -> dict:
        """Send music or audio that shows in the music player (MP3 or M4A).

        source: a file name in the files folder, a web link, or a Telegram file id.
        """
        return media.send_media("sendAudio", chat_id, {"audio": source}, caption, topic_id)

    @mcp.tool(annotations=WRITE)
    def send_voice(chat_id: int | str, source: str, caption: str | None = None, topic_id: int | None = None) -> dict:
        """Send a voice message (OGG, MP3 or M4A).

        source: a file name in the files folder, a web link, or a Telegram file id.
        """
        return media.send_media("sendVoice", chat_id, {"voice": source}, caption, topic_id)

    @mcp.tool(annotations=WRITE)
    def send_document(chat_id: int | str, source: str, caption: str | None = None, topic_id: int | None = None) -> dict:
        """Send any file as a document (up to 50 MB).

        source: a file name in the files folder, a web link, or a Telegram file id.
        """
        return media.send_media("sendDocument", chat_id, {"document": source}, caption, topic_id)

    @mcp.tool(annotations=WRITE)
    def send_sticker(chat_id: int | str, source: str, topic_id: int | None = None) -> dict:
        """Send a sticker (WEBP, TGS or WEBM).

        source: a file name in the files folder, a web link, or a Telegram file id.
        """
        return media.send_media("sendSticker", chat_id, {"sticker": source}, None, topic_id)

    @mcp.tool(annotations=WRITE)
    def send_album(chat_id: int | str, items: list[dict], caption: str | None = None, topic_id: int | None = None) -> dict:
        """Send 2 to 10 files as one album.

        items example: [{"type": "photo", "source": "a.jpg"}, {"type": "video", "source": "b.mp4"}]
        Photos and videos can be mixed. Audio and documents cannot be mixed with other types.
        """
        return media.send_album(chat_id, items, caption, topic_id)

    @mcp.tool(annotations=WRITE)
    def send_live_photo(chat_id: int | str, video: str, photo: str, caption: str | None = None) -> dict:
        """Send a live photo: a still picture plus a video of at most 10 seconds and 10 MB.

        video and photo are file names in the files folder or Telegram file ids, not web links.
        """
        return media.send_media("sendLivePhoto", chat_id, {"live_photo": video, "photo": photo}, caption)

    @mcp.tool(annotations=WRITE)
    def download_attachment(chat_id: int, message_id: int) -> dict:
        """Save the file attached to a saved message into the downloads folder (up to 20 MB)."""
        return media.download_attachment(chat_id, message_id)

    @mcp.tool(annotations=READ_ONLY, structured_output=False)
    def view_image(chat_id: int, message_id: int) -> Image:
        """Look at the picture in a saved message. Get message_id from the saved history."""
        content, image_format = media.get_image(chat_id, message_id)
        return Image(data=content, format=image_format)
