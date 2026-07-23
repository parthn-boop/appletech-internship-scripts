from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.database import init_db
from app.routers import resume, candidates, jobs, match, chat
from app.logger import get_logger

logger = get_logger(__name__)

app = FastAPI(
    title="AI-Powered Resume Screening & Candidate Matching System",
    description=(
        "Upload resumes, manage job descriptions, semantically match candidates "
        "to jobs, and ask AI-powered questions about your candidate pool."
    ),
    version="1.0.0",
)


@app.on_event("startup")
def on_startup():
    logger.info("Starting up: initializing database tables")
    init_db()


@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok", "message": "Resume Screening System API is running"}


@app.exception_handler(Exception)
def unhandled_exception_handler(request, exc):
    logger.error(f"Unhandled error on {request.url.path}: {exc}")
    return JSONResponse(status_code=500, content={"detail": "An unexpected error occurred"})


app.include_router(resume.router)
app.include_router(candidates.router)
app.include_router(jobs.router)
app.include_router(match.router)
app.include_router(chat.router)
