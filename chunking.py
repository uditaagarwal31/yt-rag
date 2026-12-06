"""Turn short caption snippets into ~60-second overlapping chunks."""
import re

import config

_NOISE = re.compile(r"\[(music|applause|laughter|__)\]", re.IGNORECASE)


def clean(text: str) -> str:
    text = _NOISE.sub(" ", text.replace("\n", " "))
    return re.sub(r"\s+", " ", text).strip()


def chunk_transcript(transcript: dict,
                     chunk_seconds: float = config.CHUNK_SECONDS,
                     overlap_seconds: float = config.OVERLAP_SECONDS) -> list[dict]:
    """Return chunks with text, start time and a link to that moment."""
    snippets = [s for s in transcript["snippets"] if clean(s["text"])]
    chunks: list[dict] = []
    i = 0
    while i < len(snippets):
        start = snippets[i]["start"]
        texts, j = [], i
        while j < len(snippets) and snippets[j]["start"] < start + chunk_seconds:
            texts.append(clean(snippets[j]["text"]))
            j += 1
        chunks.append({
            "id": f"{transcript['id']}_{int(start)}",
            "video_id": transcript["id"],
            "title": transcript["title"],
            "start": float(start),
            "text": " ".join(texts),
            "url": f"https://youtu.be/{transcript['id']}?t={int(start)}",
        })
        if j >= len(snippets):
            break
        # next chunk starts (chunk - overlap) seconds later, always moving forward
        next_start = start + chunk_seconds - overlap_seconds
        k = i + 1
        while k < len(snippets) and snippets[k]["start"] < next_start:
            k += 1
        i = k
    return chunks


def fmt_time(seconds: float) -> str:
    s = int(seconds)
    h, m, s = s // 3600, (s % 3600) // 60, s % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"
