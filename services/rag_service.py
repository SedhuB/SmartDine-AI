"""
RAG layer: embeds restaurant reviews and stores them in a FAISS index so we
can retrieve the most relevant reviews for a restaurant (or a query) and feed
them to the LLM for grounded summarization — instead of the LLM hallucinating
review content.

Index is rebuilt in-memory from SQLite each time the app starts (fine for a
few hundred reviews; for production scale you'd persist + incrementally
update the index instead).
"""
import sys
from pathlib import Path
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import EMBEDDING_MODEL_NAME
from database.db import get_all_restaurants, get_reviews_for_restaurant

_model = None
_index = None
_review_lookup = []  # list of (restaurant_id, review_text) aligned with index rows


def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL_NAME)
    return _model


def build_index():
    """Build (or rebuild) the FAISS index from all reviews currently in the DB."""
    global _index, _review_lookup
    model = _get_model()
    _review_lookup = []
    texts = []

    for restaurant in get_all_restaurants():
        reviews = get_reviews_for_restaurant(restaurant["id"])
        for review in reviews:
            _review_lookup.append((restaurant["id"], review))
            texts.append(review)

    if not texts:
        _index = None
        return

    embeddings = model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)
    dim = embeddings.shape[1]
    _index = faiss.IndexFlatIP(dim)  # cosine similarity via inner product on normalized vecs
    _index.add(embeddings.astype("float32"))


def get_relevant_reviews(restaurant_id: int, top_k: int = 5) -> list[str]:
    """Simple case: just return that restaurant's reviews (already scoped)."""
    reviews = get_reviews_for_restaurant(restaurant_id)
    return reviews[:top_k]


def semantic_search(query: str, top_k: int = 5) -> list[dict]:
    """
    General RAG retrieval: given a free-text query (e.g. 'romantic ambience',
    'fast service'), return the most semantically similar reviews across all
    restaurants, with their restaurant_id, for grounding LLM answers.
    """
    if _index is None:
        build_index()
    if _index is None or _index.ntotal == 0:
        return []

    model = _get_model()
    q_emb = model.encode([query], convert_to_numpy=True, normalize_embeddings=True).astype("float32")
    scores, idxs = _index.search(q_emb, min(top_k, _index.ntotal))

    results = []
    for score, idx in zip(scores[0], idxs[0]):
        if idx == -1:
            continue
        restaurant_id, review_text = _review_lookup[idx]
        results.append({"restaurant_id": restaurant_id, "review": review_text, "score": float(score)})
    return results
