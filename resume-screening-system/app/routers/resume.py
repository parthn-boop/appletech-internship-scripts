import os
import uuid

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.schemas import ResumeUploadResponse, CandidateOut
from app.services.resume_parser import parse_resume, ResumeParsingError
from app.services.embedding_service import embed_text, EmbeddingServiceError
from app.services.vector_store import upsert_candidate_embedding, VectorStoreError
from app.repository.candidate_repository import create_candidate
from app.logger import get_logger

router = APIRouter(prefix="/resume", tags=["Resume"])
logger = get_logger(__name__)

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}


@router.post("/upload", response_model=ResumeUploadResponse, status_code=201)
def upload_resume(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Accepts a resume file (.pdf, .docx, .txt), parses it, stores the candidate
    in the database, and indexes their embedding in the vector database.
    """
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}",
        )

    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    saved_filename = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(settings.UPLOAD_DIR, saved_filename)

    try:
        contents = file.file.read()
        if not contents:
            raise HTTPException(status_code=400, detail="Uploaded file is empty")
        with open(file_path, "wb") as f:
            f.write(contents)
    except HTTPException:
        raise
    except Exception as exc:
        logger.error(f"Failed to save uploaded file: {exc}")
        raise HTTPException(status_code=500, detail="Failed to save uploaded file")

    try:
        parsed = parse_resume(file_path)
    except ResumeParsingError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    try:
        candidate = create_candidate(db, parsed, file_path)
    except Exception as exc:
        logger.error(f"Database error while creating candidate: {exc}")
        raise HTTPException(status_code=500, detail="Failed to save candidate to database")

    try:
        embedding = embed_text(parsed["resume_text"])
        upsert_candidate_embedding(
            candidate_id=candidate.id,
            embedding=embedding,
            name=candidate.name,
            skills=candidate.skills,
            experience_years=candidate.experience_years,
        )
    except (EmbeddingServiceError, VectorStoreError) as exc:
        # Candidate is already saved in SQL; embedding failure shouldn't lose that data,
        # but the recruiter needs to know search/matching won't work for this candidate yet.
        logger.error(f"Embedding/indexing failed for candidate {candidate.id}: {exc}")
        raise HTTPException(
            status_code=207,
            detail=f"Candidate saved, but embedding/indexing failed: {exc}",
        )

    return ResumeUploadResponse(
        message="Resume uploaded and processed successfully",
        candidate=CandidateOut.model_validate(candidate),
    )
