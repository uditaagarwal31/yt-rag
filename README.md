# Ask Masoom's Channel — RAG over YouTube transcripts

Ask a question in plain English and get an answer drawn only from
[@MasoomMinawala](https://www.youtube.com/@MasoomMinawala)'s videos, with
links that jump to the exact moment in each video.

```
YouTube channel ─► yt-dlp (video list) ─► youtube-transcript-api (captions)
      ─► 60s overlapping chunks ─► bge-small embeddings ─► Chroma
question ─► embed ─► top-20 ─► max 2 per video ─► top-5 ─► Claude ─► answer + timestamp links
```

## Setup
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env    # then paste your Anthropic API key into .env
```

## Run it, in order
```bash
python step1_list_videos.py                # -> data/videos.json
python step2_fetch_transcripts.py --limit 10   # try 10 first
python step2_fetch_transcripts.py          # then the rest (re-runnable)
python step3_build_index.py                # -> data/chroma/
python rag.py "What does she say about building a personal brand?"
streamlit run app.py
```

**Run step 2 from your own computer.** YouTube blocks most cloud/server IPs.
If you see the "blocking requests" message, wait a few hours and re-run;
transcripts already saved are skipped.

## Evaluate
Write ~25 questions where you know the answer's video and timestamp in
`eval/questions.jsonl`, then:
```bash
python -m eval.run_eval
```
It reports how often the right video, and the right moment (±90s), lands in
the top 5. Change one thing at a time (chunk size, embedding model, top-k) and
record the before/after numbers here.

| Setup | Right video @5 | Right moment @5 |
|---|---|---|
| Baseline: 60s chunks, bge-small | | |

## Notes
- Some videos only have Hindi or auto-generated captions; step 2 asks YouTube
  to translate those to English and records that in each transcript file.
  If Hindi/Hinglish content retrieves poorly, try a multilingual embedding
  model such as `intfloat/multilingual-e5-small` (it expects `query: ` and
  `passage: ` prefixes; update `config.py` and step 3).
- Transcripts aren't committed (`data/` is git-ignored). Anyone can rebuild them
  with the scripts.

## Ideas for next steps
- Hybrid search: add BM25 keyword search and merge rankings
- Re-rank the top 20 with a cross-encoder
- Filters by video date or title
- FastAPI `/ask` endpoint + deployment
