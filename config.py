"""
Central configuration for SmartDine AI.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = str(DATA_DIR / "smartdine.db")
FAISS_INDEX_DIR = DATA_DIR / "faiss_index"
FAISS_INDEX_DIR.mkdir(exist_ok=True)

# Gemini (AI Studio) — the LLM
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-flash-lite-latest")

# Google Cloud (Places + Geocoding) — the location/restaurant data
GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY", "")

# Search radius: expands automatically while searching, capped for display
DEFAULT_SEARCH_RADIUS_M = 3000
MAX_SEARCH_RADIUS_M = 20000
RADIUS_STEP_M = 3000

TOP_N_RECOMMENDATIONS = 3
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"