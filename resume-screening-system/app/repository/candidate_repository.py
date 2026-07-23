from typing import List, Optional

from sqlalchemy.orm import Session

from app.models import Candidate


def create_candidate(db: Session, candidate_data: dict, resume_file_path: str) -> Candidate:
    candidate = Candidate(
        name=candidate_data.get("name"),
        email=candidate_data.get("email"),
        phone=candidate_data.get("phone"),
        skills=candidate_data.get("skills"),
        experience_years=candidate_data.get("experience_years"),
        resume_text=candidate_data.get("resume_text"),
        resume_file_path=resume_file_path,
    )
    db.add(candidate)
    db.commit()
    db.refresh(candidate)
    return candidate


def get_candidate_by_id(db: Session, candidate_id: int) -> Optional[Candidate]:
    return db.query(Candidate).filter(Candidate.id == candidate_id).first()


def get_all_candidates(db: Session, skip: int = 0, limit: int = 100) -> List[Candidate]:
    return db.query(Candidate).offset(skip).limit(limit).all()
