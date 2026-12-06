"""Step 2: download transcripts, one JSON file per video.

Run this on your laptop (home internet). YouTube blocks most cloud/server IPs.
Safe to re-run: videos already downloaded are skipped.

Run:  python step2_fetch_transcripts.py            # all videos
      python step2_fetch_transcripts.py --limit 10 # try a few first
Out:  data/transcripts/<video_id>.json
"""
import argparse
import json
import time
import random

from youtube_transcript_api import (
    NoTranscriptFound,
    RequestBlocked,
    TranscriptsDisabled,
    VideoUnavailable,
    YouTubeTranscriptApi,
)

import config


def pick_transcript(api: YouTubeTranscriptApi, video_id: str):
    """Prefer English; otherwise translate whatever exists into English."""
    tlist = api.list(video_id)
    try:
        t = tlist.find_transcript(config.PREFERRED_LANGUAGES)
        return t.fetch(), t.language_code, False
    except NoTranscriptFound:
        pass
    for t in tlist:  # e.g. Hindi auto-captions
        if t.is_translatable:
            return t.translate("en").fetch(), t.language_code, True
    t = next(iter(tlist))  # last resort: keep original language
    return t.fetch(), t.language_code, False


def main(limit: int | None) -> None:
    videos = json.loads(config.VIDEOS_FILE.read_text())
    if limit:
        videos = videos[:limit]
    config.TRANSCRIPTS_DIR.mkdir(parents=True, exist_ok=True)
    api = YouTubeTranscriptApi()

    ok = skipped = failed = 0
    for i, v in enumerate(videos, 1):
        out = config.TRANSCRIPTS_DIR / f"{v['id']}.json"
        if out.exists():
            skipped += 1
            continue
        try:
            fetched, lang, translated = pick_transcript(api, v["id"])
            snippets = [{"text": s.text, "start": s.start, "duration": s.duration}
                        for s in fetched]
            out.write_text(json.dumps({
                "id": v["id"], "title": v["title"], "language": lang,
                "translated": translated, "snippets": snippets,
            }, ensure_ascii=False))
            ok += 1
            print(f"[{i}/{len(videos)}] ok   {v['title'][:60]} ({lang}{', translated' if translated else ''})")
        except RequestBlocked:
            print("\nYouTube is blocking requests from this IP. Stop, wait a few "
                  "hours (or switch networks), then re-run; finished videos are kept.")
            break
        except (TranscriptsDisabled, NoTranscriptFound, VideoUnavailable, StopIteration) as e:
            failed += 1
            print(f"[{i}/{len(videos)}] skip {v['title'][:60]} ({type(e).__name__})")
        time.sleep(config.SLEEP_BETWEEN_REQUESTS + random.uniform(0, 10))

    print(f"\nDone. new={ok} already_had={skipped} no_transcript={failed}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--limit", type=int, default=None)
    main(p.parse_args().limit)
