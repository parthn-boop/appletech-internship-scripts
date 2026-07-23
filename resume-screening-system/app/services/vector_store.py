from functools import lru_cache
from typing import List, Dict, Any

from app.config import settings
from app.logger import get_logger

logger = get_logger(__name__)


class VectorStoreError(Exception):
    """Raised when a ChromaDB operation fails."""


@lru_cache(maxsize=1)
def _get_collection():
    try:
        import chromadb
        client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
        collection = client.get_or_create_collection(name=settings.CHROMA_COLLECTION_NAME)
        return collection
    except Exception as exc:
        logger.error(f"Failed to initialize ChromaDB collection: {exc}")
        raise VectorStoreError("Vector database could not be initialized") from exc


def upsert_candidate_embedding(
    candidate_id: int,
    embedding: List[float],
    name: str,
    skills: str,
    experience_years: float,
) -> None:
    """Adds or updates a candidate's embedding + metadata in ChromaDB."""
    try:
        collection = _get_collection()
        collection.upsert(
            ids=[str(candidate_id)],
            embeddings=[embedding],
            metadatas=[{
                "candidate_id": candidate_id,
                "name": name or "",
                "skills": skills or "",
                "experience": experience_years or 0.0,
            }],
        )
    except Exception as exc:
        logger.error(f"Failed to upsert embedding for candidate {candidate_id}: {exc}")
        raise VectorStoreError("Failed to store candidate embedding") from exc


def query_similar_candidates(query_embedding: List[float], top_k: int = 5) -> List[Dict[str, Any]]:
    """
    Returns the top_k most similar candidates to the given embedding.
    Each result contains candidate_id, metadata, and a similarity score (0-1, higher = closer).
    """
    try:
        collection = _get_collection()
        count = collection.count()
        if count == 0:
            return []

        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=min(top_k, count),
        )

        matches = []
        ids = results.get("ids", [[]])[0]
        distances = results.get("distances", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]

        for candidate_id, distance, metadata in zip(ids, distances, metadatas):
            # ChromaDB default distance is squared L2; convert to a 0-1 similarity-like score
            similarity = 1 / (1 + distance)
            matches.append({
                "candidate_id": int(candidate_id),
                "metadata": metadata,
                "score": round(similarity, 4),
            })

        return matches
    except Exception as exc:
        logger.error(f"Vector similarity query failed: {exc}")
        raise VectorStoreError("Failed to query vector database") from exc
