from typing import List, Dict, Any

from app.services.embedding_service import embed_text, EmbeddingServiceError
from app.services.vector_store import query_similar_candidates, VectorStoreError
from app.services.llm_service import generate_answer, LLMServiceError
from app.logger import get_logger

logger = get_logger(__name__)


class RAGError(Exception):
    """Raised when the RAG search + answer pipeline fails."""


def _build_context(matches: List[Dict[str, Any]]) -> str:
    lines = []
    for m in matches:
        meta = m["metadata"]
        lines.append(
            f"- {meta.get('name') or 'Unknown candidate'} "
            f"(experience: {meta.get('experience', 'N/A')} years, "
            f"skills: {meta.get('skills', 'N/A')})"
        )
    return "\n".join(lines)


def answer_question(question: str, top_k: int = 3) -> Dict[str, Any]:
    """
    RAG pipeline:
    1. Embed the recruiter's question
    2. Retrieve the most relevant candidates from ChromaDB (semantic search)
    3. Build a context block from those candidates
    4. Ask the LLM to answer the question using only that context
    """
    try:
        question_embedding = embed_text(question)
    except EmbeddingServiceError as exc:
        raise RAGError(str(exc)) from exc

    try:
        matches = query_similar_candidates(question_embedding, top_k=top_k)
    except VectorStoreError as exc:
        raise RAGError(str(exc)) from exc

    if not matches:
        return {
            "answer": "No candidates have been indexed yet. Upload resumes first.",
            "matches": [],
        }

    context = _build_context(matches)
    prompt = (
        "You are a recruiting assistant. Answer the recruiter's question "
        "using ONLY the candidate information below. Be concise.\n\n"
        f"Candidate information:\n{context}\n\n"
        f"Question: {question}\nAnswer:"
    )

    try:
        answer = generate_answer(prompt)
    except LLMServiceError as exc:
        raise RAGError(str(exc)) from exc

    return {"answer": answer, "matches": matches}
