from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import JobCreate, JobOut
from app.repository.job_repository import create_job
from app.logger import get_logger

router = APIRouter(prefix="/jobs", tags=["Jobs"])
logger = get_logger(__name__)


@router.post("", response_model=JobOut, status_code=201)
def create_job_posting(job: JobCreate, db: Session = Depends(get_db)):
    """Creates a new job description that candidates can later be matched against."""
    try:
        return create_job(db, job)
    except Exception as exc:
        logger.error(f"Failed to create job: {exc}")
        raise HTTPException(status_code=500, detail="Failed to create job")
