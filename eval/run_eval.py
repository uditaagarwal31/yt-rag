"""Step 6: measure retrieval quality on questions you wrote yourself.

Fill eval/questions.jsonl with one JSON object per line:
  {"question": "...", "video_id": "abc123XYZ", "start": 245}
where video_id + start (seconds) is where the answer actually is.

Run:  python -m eval.run_eval
"""
import json
from pathlib import Path

from rag import retrieve

WINDOW = 90  # a hit counts if a retrieved chunk starts within 90s of the answer


def main() -> None:
    path = Path(__file__).parent / "questions.jsonl"
    qs = [json.loads(l) for l in path.read_text().splitlines() if l.strip()]
    video_hits = moment_hits = 0
    for q in qs:
        results = retrieve(q["question"])
        vids = [r["video_id"] for r in results]
        v_hit = q["video_id"] in vids
        m_hit = any(r["video_id"] == q["video_id"] and abs(r["start"] - q["start"]) <= WINDOW
                    for r in results)
        video_hits += v_hit
        moment_hits += m_hit
        print(f"{'✓' if m_hit else ('~' if v_hit else '✗')}  {q['question']}")

    n = len(qs)
    print(f"\nRight video in top 5:  {video_hits}/{n} = {video_hits / n:.0%}")
    print(f"Right moment in top 5: {moment_hits}/{n} = {moment_hits / n:.0%}")


if __name__ == "__main__":
    main()
