"""Step 3: chunk every transcript, embed the chunks, store them in Chroma.

Run:  python step3_build_index.py
Out:  data/chroma/  (a local vector database)
"""
import json

import chromadb
from sentence_transformers import SentenceTransformer

import config
from chunking import chunk_transcript


def main() -> None:
    files = sorted(config.TRANSCRIPTS_DIR.glob("*.json"))
    if not files:
        raise SystemExit("No transcripts found. Run step2_fetch_transcripts.py first.")

    chunks = []
    for f in files:
        chunks.extend(chunk_transcript(json.loads(f.read_text())))
    print(f"{len(files)} videos -> {len(chunks)} chunks")

    model = SentenceTransformer(config.EMBED_MODEL)
    embeddings = model.encode([c["text"] for c in chunks], batch_size=64,
                              normalize_embeddings=True, show_progress_bar=True)

    client = chromadb.PersistentClient(path=config.CHROMA_DIR)
    try:  # rebuild from scratch so re-runs don't duplicate
        client.delete_collection(config.COLLECTION)
    except Exception:
        pass
    col = client.create_collection(config.COLLECTION, metadata={"hnsw:space": "cosine"})

    batch = 1000
    for b in range(0, len(chunks), batch):
        part = chunks[b:b + batch]
        col.add(
            ids=[c["id"] for c in part],
            documents=[c["text"] for c in part],
            embeddings=embeddings[b:b + batch].tolist(),
            metadatas=[{k: c[k] for k in ("video_id", "title", "start", "url")} for c in part],
        )
    print(f"Indexed {col.count()} chunks into {config.CHROMA_DIR}")


if __name__ == "__main__":
    main()
