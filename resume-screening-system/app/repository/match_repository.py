from typing import List

from sqlalchemy.orm import Session

from app.models import MatchResult


def save_match_results(db: Session, job_id: int, matches: List[dict]) -> List[MatchResult]:
    """Persists ranking results so they can be looked up again later without re-computing."""
    saved = []
    for match in matches:
        result = MatchResult(
            candidate_id=match["candidate_id"],
            job_id=job_id,
            score=match["score"],
        )
        db.add(result)
        saved.append(result)

    db.commit()
    for result in saved:
        db.refresh(result)

    return saved
