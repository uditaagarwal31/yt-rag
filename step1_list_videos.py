"""Step 1: list every video on the channel (IDs + titles). No downloads.

Run:  python step1_list_videos.py
Out:  data/videos.json
"""
import json

from yt_dlp import YoutubeDL

import config


def list_videos(channel_url: str) -> list[dict]:
    opts = {"extract_flat": True, "quiet": True, "skip_download": True}
    with YoutubeDL(opts) as ydl:
        info = ydl.extract_info(channel_url, download=False)

    videos = []
    for e in info.get("entries") or []:
        if not e or not e.get("id"):
            continue
        videos.append({
            "id": e["id"],
            "title": e.get("title") or "",
            "duration": e.get("duration"),  # seconds, may be None
        })
    return videos


if __name__ == "__main__":
    videos = list_videos(config.CHANNEL_URL)
    config.VIDEOS_FILE.parent.mkdir(parents=True, exist_ok=True)
    config.VIDEOS_FILE.write_text(json.dumps(videos, indent=2, ensure_ascii=False))
    print(f"Found {len(videos)} videos -> {config.VIDEOS_FILE}")
