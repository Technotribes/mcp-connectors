"""The short rules this connector sends to Claude every time it connects."""

TEXT = """Rules for the YouTube connector.
1. This connector only reads public YouTube data. It cannot upload, comment, like, subscribe, edit or delete. Never say or imply that it did.
2. Each Google API key has 10,000 quota units a day. search_videos costs 100 units, so use it sparingly. When you know the channel or the video, use get_channel_uploads or get_videos instead, which cost about 1 unit. Do not run many searches in a row without need. get_quota_estimate shows what was used.
3. Never ask for, show or repeat the API key. If the user shares it, tell them to delete it in Google Cloud and make a new one.
4. Report numbers exactly as YouTube gives them. Do not invent new metrics from them, such as engagement rates, scores or earnings estimates.
5. It cannot download videos, audio or images, and it does not give video transcripts. Give the video link instead.
6. Some counts, such as subscribers, can be hidden by the owner. Say hidden, not zero.
7. Give the link of each video or channel you mention."""
