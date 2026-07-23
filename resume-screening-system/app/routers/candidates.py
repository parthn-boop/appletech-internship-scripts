from typing import List

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import CandidateOut
from app.repository.candidate_repository import get_all_candidates

router = APIRouter(prefix="/candidates", tags=["Candidates"])


@router.get("", response_model=List[CandidateOut])
def list_candidates(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """Returns all candidates currently stored in the system."""
    candidates = get_all_candidates(db, skip=skip, limit=limit)
    return candidates
