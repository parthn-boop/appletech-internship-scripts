from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field


# ---------------- Candidate ----------------
class CandidateOut(BaseModel):
    id: int
    name: Optional[str]
    email: Optional[str]
    phone: Optional[str]
    skills: Optional[str]
    experience_years: Optional[float]
    created_at: datetime

    model_config = {"from_attributes": True}


class ResumeUploadResponse(BaseModel):
    message: str
    candidate: CandidateOut


# ---------------- Job ----------------
class JobCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=255)
    description: str = Field(..., min_length=10)
    required_skills: Optional[str] = None  # comma-separated, e.g. "python,sql,fastapi"


class JobOut(BaseModel):
    id: int
    title: str
    description: str
    required_skills: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


# ---------------- Match ----------------
class MatchRequest(BaseModel):
    job_id: int
    top_k: int = Field(default=5, ge=1, le=50)


class MatchCandidateResult(BaseModel):
    candidate_id: int
    name: Optional[str]
    email: Optional[str]
    skills: Optional[str]
    score: float


class MatchResponse(BaseModel):
    job_id: int
    results: List[MatchCandidateResult]


# ---------------- Chat / RAG ----------------
class ChatRequest(BaseModel):
    question: str = Field(..., min_length=3)
    top_k: int = Field(default=3, ge=1, le=20)


class ChatResponse(BaseModel):
    question: str
    answer: str
    sources: List[MatchCandidateResult]


# ---------------- Generic error ----------------
class ErrorResponse(BaseModel):
    detail: str
