from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import MatchRequest, MatchResponse, MatchCandidateResult
from app.repository.job_repository import get_job_by_id
from app.repository.match_repository import save_match_results
from app.services.ranking_service import rank_candidates_for_job, RankingError
from app.logger import get_logger

router = APIRouter(prefix="/match", tags=["Match"])
logger = get_logger(__name__)


@router.post("", response_model=MatchResponse)
def match_candidates(request: MatchRequest, db: Session = Depends(get_db)):
    """
    Ranks all indexed candidates against a job description using
    semantic similarity (embeddings + vector search) and persists the results.
    """
    job = get_job_by_id(db, request.job_id)
    if job is None:
        raise HTTPException(status_code=404, detail=f"Job with id {request.job_id} not found")

    try:
        matches = rank_candidates_for_job(job.description, top_k=request.top_k)
    except RankingError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    if matches:
        try:
            save_match_results(db, job.id, matches)
        except Exception as exc:
            logger.error(f"Failed to persist match results: {exc}")
            # Non-fatal: recruiter still gets the ranking even if it wasn't saved

    results = [
        MatchCandidateResult(
            candidate_id=m["candidate_id"],
            name=m["metadata"].get("name"),
            email=None,
            skills=m["metadata"].get("skills"),
            score=m["score"],
        )
        for m in matches
    ]

    return MatchResponse(job_id=job.id, results=results)
