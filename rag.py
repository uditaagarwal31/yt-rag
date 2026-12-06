"""Step 4: retrieve relevant chunks and have Claude answer with citations.

Try it:  python rag.py "What does she say about building a personal brand?"
"""
import sys
from functools import lru_cache

import anthropic
import chromadb
from sentence_transformers import SentenceTransformer

import config
from chunking import fmt_time

SYSTEM_PROMPT = """You answer questions using ONLY the video transcript excerpts provided.
Rules:
- Cite every claim with its source number in square brackets, e.g. [2].
- If the excerpts don't answer the question, say so plainly. Don't guess.
- Transcripts are auto-generated and may contain errors or translation artifacts; \
read past obvious mistakes, but don't invent details.
- Keep answers concise: a short paragraph or a few bullets."""


@lru_cache
def _model() -> SentenceTransformer:
    return SentenceTransformer(config.EMBED_MODEL)


@lru_cache
def _collection():
    return chromadb.PersistentClient(path=config.CHROMA_DIR).get_collection(config.COLLECTION)


def retrieve(question: str, k: int = config.TOP_K) -> list[dict]:
    """Vector search, then keep at most MAX_PER_VIDEO chunks per video."""
    q = _model().encode(config.QUERY_PREFIX + question, normalize_embeddings=True)
    res = _collection().query(query_embeddings=[q.tolist()], n_results=config.CANDIDATES)

    results, per_video = [], {}
    for doc, meta, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0]):
        vid = meta["video_id"]
        if per_video.get(vid, 0) >= config.MAX_PER_VIDEO:
            continue
        per_video[vid] = per_video.get(vid, 0) + 1
        results.append({**meta, "text": doc, "score": round(1 - dist, 3)})
        if len(results) == k:
            break
    return results


def answer(question: str) -> dict:
    sources = retrieve(question)
    context = "\n\n".join(
        f"[{i}] \"{s['title']}\" at {fmt_time(s['start'])}\n{s['text']}"
        for i, s in enumerate(sources, 1)
    )
    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from env / .env
    msg = client.messages.create(
        model=config.ANTHROPIC_MODEL,
        max_tokens=800,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user",
                   "content": f"Excerpts:\n\n{context}\n\nQuestion: {question}"}],
    )
    text = "".join(b.text for b in msg.content if b.type == "text")
    return {"answer": text, "sources": sources}


if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or "What advice does she give to people starting a business?"
    out = answer(q)
    print(out["answer"], "\n\nSources:")
    for i, s in enumerate(out["sources"], 1):
        print(f"  [{i}] {s['title']} @ {fmt_time(s['start'])}  {s['url']}")
