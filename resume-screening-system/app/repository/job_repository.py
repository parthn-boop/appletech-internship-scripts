from typing import Optional

from sqlalchemy.orm import Session

from app.models import Job
from app.schemas import JobCreate


def create_job(db: Session, job_data: JobCreate) -> Job:
    job = Job(
        title=job_data.title,
        description=job_data.description,
        required_skills=job_data.required_skills,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def get_job_by_id(db: Session, job_id: int) -> Optional[Job]:
    return db.query(Job).filter(Job.id == job_id).first()
