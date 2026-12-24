"""Print random chunks to write eval questions from."""
import json, random
import config
from chunking import chunk_transcript, fmt_time

chunks = []
for f in config.TRANSCRIPTS_DIR.glob("*.json"):
    chunks.extend(chunk_transcript(json.loads(f.read_text())))

for c in random.sample(chunks, 5):
    print(f'\n{c["title"]} @ {fmt_time(c["start"])}')
    print(f'video_id={c["video_id"]}  start={int(c["start"])}')
    print(c["text"][:600])