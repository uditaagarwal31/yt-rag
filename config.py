"""Shared settings. Change these in one place."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).parent

# --- Source ---------------------------------------------------------------
CHANNEL_URL = "https://www.youtube.com/@MasoomMinawala/videos"
VIDEOS_FILE = ROOT / "data" / "videos.json"
TRANSCRIPTS_DIR = ROOT / "data" / "transcripts"

# Caption languages to try, in order. Many videos on this channel may only
# have Hindi or auto-generated captions; anything not in this list is
# translated to English by YouTube when possible.
PREFERRED_LANGUAGES = ["en", "en-IN", "en-US", "en-GB"]
SLEEP_BETWEEN_REQUESTS = 15.0  # seconds; be gentle with YouTube

# --- Chunking -------------------------------------------------------------
CHUNK_SECONDS = 60     # target length of each chunk
OVERLAP_SECONDS = 15   # how much consecutive chunks overlap

# --- Embeddings + vector store -------------------------------------------
EMBED_MODEL = "BAAI/bge-small-en-v1.5"
# bge models work best when queries (not passages) get this prefix
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
CHROMA_DIR = str(ROOT / "data" / "chroma")
COLLECTION = "masoom_minawala"

# --- Retrieval ------------------------------------------------------------
TOP_K = 5              # chunks sent to the LLM
CANDIDATES = 20        # chunks pulled from Chroma before diversifying
MAX_PER_VIDEO = 2      # avoid 5 chunks from the same video

# --- LLM ------------------------------------------------------------------
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5")
