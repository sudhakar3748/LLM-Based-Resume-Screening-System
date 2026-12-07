"""
Semantic Similarity Engine
--------------------------
Primary:  SentenceTransformers (all-MiniLM-L6-v2) – true semantic embeddings.
Fallback: TF-IDF cosine similarity – used if sentence-transformers is unavailable.

The model is loaded once at module level and cached across requests.
"""

from __future__ import annotations
import logging
from typing import List

import numpy as np

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# One-time model load (cached at module level)
# ---------------------------------------------------------------------------
_st_model = None
_USE_SENTENCE_TRANSFORMERS = False

def _load_model():
    """Attempt to load sentence-transformers model once. Cache result."""
    global _st_model, _USE_SENTENCE_TRANSFORMERS
    if _st_model is not None:
        return  # already loaded

    try:
        from sentence_transformers import SentenceTransformer
        logger.info("Loading SentenceTransformer model (all-MiniLM-L6-v2)…")
        _st_model = SentenceTransformer("all-MiniLM-L6-v2")
        _USE_SENTENCE_TRANSFORMERS = True
        logger.info("✅ SentenceTransformer model loaded — using real semantic embeddings.")
    except Exception as exc:
        logger.warning(
            f"SentenceTransformers unavailable ({exc}). "
            "Falling back to TF-IDF cosine similarity."
        )
        _USE_SENTENCE_TRANSFORMERS = False


# Load on import
_load_model()


# ---------------------------------------------------------------------------
# TF-IDF fallback helpers
# ---------------------------------------------------------------------------
def _tfidf_similarity(text1: str, text2: str) -> float:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity as cos_sim

    try:
        vec = TfidfVectorizer(ngram_range=(1, 2), stop_words="english", sublinear_tf=True)
        mat = vec.fit_transform([text1, text2])
        score = cos_sim(mat[0:1], mat[1:2])[0][0]
        return round(float(np.clip(score * 100, 0.0, 100.0)), 1)
    except Exception:
        tokens1 = set(text1.lower().split())
        tokens2 = set(text2.lower().split())
        if not tokens1 or not tokens2:
            return 0.0
        jaccard = len(tokens1 & tokens2) / len(tokens1 | tokens2)
        return round(jaccard * 100, 1)


def _tfidf_batch(target: str, candidates: List[str]) -> List[float]:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity as cos_sim

    try:
        all_texts = [target] + candidates
        vec = TfidfVectorizer(ngram_range=(1, 2), stop_words="english", sublinear_tf=True)
        mat = vec.fit_transform(all_texts)
        sims = cos_sim(mat[0:1], mat[1:])[0]
        return [round(float(np.clip(s * 100, 0.0, 100.0)), 1) for s in sims]
    except Exception:
        return [_tfidf_similarity(target, c) for c in candidates]


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------
def compute_semantic_similarity(text1: str, text2: str) -> float:
    """
    Return a 0–100 similarity score between two text documents.

    Uses SentenceTransformer embeddings (true semantic understanding) when
    available, otherwise falls back to TF-IDF cosine similarity.
    """
    if not text1 or not text2:
        return 0.0

    if _USE_SENTENCE_TRANSFORMERS and _st_model is not None:
        try:
            from sentence_transformers import util as st_util
            emb1, emb2 = _st_model.encode([text1, text2], show_progress_bar=False)
            score = float(st_util.cos_sim(emb1, emb2)[0][0])
            return round(float(np.clip(score * 100, 0.0, 100.0)), 1)
        except Exception as exc:
            logger.warning(f"SentenceTransformer inference failed ({exc}). Using TF-IDF fallback.")

    return _tfidf_similarity(text1, text2)


def batch_semantic_similarity(target_text: str, candidate_texts: List[str]) -> List[float]:
    """
    Efficiently compute similarities for many candidates against one job description.

    SentenceTransformers encodes all texts in one batched forward pass for speed.
    """
    if not target_text or not candidate_texts:
        return [0.0] * len(candidate_texts)

    if _USE_SENTENCE_TRANSFORMERS and _st_model is not None:
        try:
            from sentence_transformers import util as st_util
            all_texts = [target_text] + candidate_texts
            embeddings = _st_model.encode(all_texts, show_progress_bar=False, batch_size=32)
            target_emb = embeddings[0]
            candidate_embs = embeddings[1:]
            scores = st_util.cos_sim(target_emb, candidate_embs)[0]
            return [round(float(np.clip(float(s) * 100, 0.0, 100.0)), 1) for s in scores]
        except Exception as exc:
            logger.warning(f"Batch SentenceTransformer inference failed ({exc}). Using TF-IDF.")

    return _tfidf_batch(target_text, candidate_texts)


def get_embedding_backend() -> str:
    """Return a human-readable label for the currently active embedding backend."""
    return "SentenceTransformers (all-MiniLM-L6-v2)" if _USE_SENTENCE_TRANSFORMERS else "TF-IDF Cosine (fallback)"
