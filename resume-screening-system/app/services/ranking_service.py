from typing import List, Dict, Any

from app.services.embedding_service import embed_text, EmbeddingServiceError
from app.services.vector_store import query_similar_candidates, VectorStoreError
from app.logger import get_logger

logger = get_logger(__name__)


class RankingError(Exception):
    """Raised when candidate ranking fails."""


def rank_candidates_for_job(job_description: str, top_k: int = 5) -> List[Dict[str, Any]]:
    """
    Embeds the job description and finds the most similar candidates
    using the ChromaDB vector store (semantic search via KNN-style query).
    """
    try:
        job_embedding = embed_text(job_description)
    except EmbeddingServiceError as exc:
        raise RankingError(str(exc)) from exc

    try:
        matches = query_similar_candidates(job_embedding, top_k=top_k)
    except VectorStoreError as exc:
        raise RankingError(str(exc)) from exc

    return matches
