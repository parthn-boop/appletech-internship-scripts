from functools import lru_cache
from typing import List

from app.config import settings
from app.logger import get_logger

logger = get_logger(__name__)


class EmbeddingServiceError(Exception):
    """Raised when text embedding generation fails."""


@lru_cache(maxsize=1)
def _get_model():
    """
    Lazily loads the sentence-transformers model once and reuses it.
    Using a free local model means no API key or per-call cost.
    """
    try:
        from sentence_transformers import SentenceTransformer
        logger.info(f"Loading embedding model: {settings.EMBEDDING_MODEL_NAME}")
        return SentenceTransformer(settings.EMBEDDING_MODEL_NAME)
    except Exception as exc:
        logger.error(f"Failed to load embedding model: {exc}")
        raise EmbeddingServiceError(f"Embedding model could not be loaded: {exc}") from exc


def embed_text(text: str) -> List[float]:
    """Returns a single embedding vector for the given text."""
    if not text or not text.strip():
        raise EmbeddingServiceError("Cannot embed empty text")

    try:
        model = _get_model()
        vector = model.encode(text, convert_to_numpy=True)
        return vector.tolist()
    except EmbeddingServiceError:
        raise
    except Exception as exc:
        logger.error(f"Embedding generation failed: {exc}")
        raise EmbeddingServiceError(f"Failed to generate embedding: {exc}") from exc


def embed_batch(texts: List[str]) -> List[List[float]]:
    """Returns embedding vectors for a list of texts (more efficient than one-by-one)."""
    try:
        model = _get_model()
        vectors = model.encode(texts, convert_to_numpy=True)
        return vectors.tolist()
    except Exception as exc:
        logger.error(f"Batch embedding generation failed: {exc}")
        raise EmbeddingServiceError("Failed to generate batch embeddings") from exc
