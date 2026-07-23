from fastapi import APIRouter, HTTPException

from app.schemas import ChatRequest, ChatResponse, MatchCandidateResult
from app.services.rag_service import answer_question, RAGError
from app.logger import get_logger

router = APIRouter(prefix="/chat", tags=["Chat"])
logger = get_logger(__name__)


@router.post("", response_model=ChatResponse)
def chat_with_candidates(request: ChatRequest):
    """
    Answers a recruiter's natural-language question about candidates using
    Retrieval-Augmented Generation: relevant candidates are retrieved from
    the vector database, then an LLM answers using only that context.
    """
    try:
        result = answer_question(request.question, top_k=request.top_k)
    except RAGError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    sources = [
        MatchCandidateResult(
            candidate_id=m["candidate_id"],
            name=m["metadata"].get("name"),
            email=None,
            skills=m["metadata"].get("skills"),
            score=m["score"],
        )
        for m in result.get("matches", [])
    ]

    return ChatResponse(question=request.question, answer=result["answer"], sources=sources)
