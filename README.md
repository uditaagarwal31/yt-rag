# 🎬 YouTube Transcript Search — RAG-Powered Video Q&A

Ask a question in plain English and get an answer drawn **only** from a
YouTube channel's videos, with citations that link to the exact moment in
each video. Point it at any channel by changing `CHANNEL_URL` in `config.py`.

![Demo](docs/demo.gif)
<!-- Record a short GIF or screenshot of the Streamlit app and save it as docs/demo.gif -->

## Why
Hours of long-form video are hard to search: YouTube search matches titles,
not what's actually said. A plain LLM would answer from general knowledge or
make things up. This project uses retrieval-augmented generation (RAG) to
ground every answer in the videos themselves.

## How it works

```
YouTube channel
   │  yt-dlp                → list of video IDs + titles
   │  youtube-transcript-api → captions (English, or translated to English)
   ▼
60-second chunks (15s overlap), each with a start timestamp
   │  sentence-transformers (bge-small-en-v1.5, 384-dim)
   ▼
ChromaDB (cosine similarity)

Question ─► embed ─► top 20 chunks ─► max 2 per video ─► top 5
         ─► Claude answers ONLY from those excerpts, with [1]-style citations
         ─► Streamlit UI: answer + timestamp links + embedded clips
```

### Key design decisions
- **Time-based chunks.** Every result links to the exact second in the video.
- **Max 2 chunks per video.** Stops one long video from crowding out the
  others, so answers draw on several videos.
- **Grounded prompting.** Claude must cite every claim and say so when the
  excerpts don't cover the question, which reduces hallucinations.
- **Re-runnable ingestion.** Transcripts are cached to disk, so the pipeline
  survives YouTube rate limits and can resume after interruptions.

## Tech stack
Python · yt-dlp · youtube-transcript-api · sentence-transformers · ChromaDB ·
Anthropic Claude API · Streamlit

## Evaluation

I wrote a test set of questions, each labeled with the video and timestamp
where the answer appears (`eval/questions.jsonl`). The script measures how
often retrieval returns:
- **Right video @5:** the correct video among the top 5 chunks
- **Right moment @5:** a chunk within ±90 seconds of the answer

| Setup | Videos | Questions | Right video @5 | Right moment @5 |
|---|---|---|---|---|
| Baseline: 60s chunks, bge-small, top-5, max 2/video | 11 | 15 | 93% | 93% |
| _next experiment…_ | | | | |

**Debugging note:** the first evaluation run scored 20%. Rather than tuning
the system, I traced the gap to malformed test data: trailing spaces in
video IDs and answers embedded in the question text. After fixing the
dataset, the true baseline was 93%.

## Project structure
```
config.py                   settings (channel, chunk size, models, top-k)
step1_list_videos.py        list the channel's videos
step2_fetch_transcripts.py  download transcripts (cached, re-runnable)
chunking.py                 split transcripts into timed chunks
step3_build_index.py        embed chunks and store them in ChromaDB
rag.py                      retrieve + generate an answer with citations
app.py                      Streamlit UI
eval/run_eval.py            retrieval metrics
eval/compare_answers.py     expected vs. generated answers, for grading
eval/questions.jsonl        test questions
```

## Run it locally
```bash
python3 -m venv .venv && source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env        # add your ANTHROPIC_API_KEY
# set CHANNEL_URL in config.py to the channel you want to search

python step1_list_videos.py
python step2_fetch_transcripts.py --limit 20   # run in batches; re-runnable
python step3_build_index.py
python rag.py "What advice does she give about money in relationships?"
streamlit run app.py
python -m eval.run_eval
```

> Run step 2 from a home network. YouTube blocks most cloud/server IPs, and
> fetching too fast triggers temporary blocks.

Transcripts and the vector database aren't committed (`data/` is git-ignored);
the scripts rebuild them.

## Limitations
- Auto-generated and translated captions contain errors, which can affect
  retrieval and answers.
- The test set is small and was written by one person; scores will shift as
  more videos and questions are added.

## Next steps
- Grow the test set to 30+ questions across more videos
- Hybrid search (vector + BM25 keyword) and cross-encoder re-ranking
- Multilingual embeddings for Hindi/Hinglish content
- FastAPI endpoint and cloud deployment
