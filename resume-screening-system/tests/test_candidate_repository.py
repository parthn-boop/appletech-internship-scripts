import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.repository.candidate_repository import (
    create_candidate,
    get_candidate_by_id,
    get_all_candidates,
)


@pytest.fixture()
def db_session():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(bind=engine)
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    yield session
    session.close()


def test_create_and_get_candidate(db_session):
    data = {
        "name": "Jane Doe",
        "email": "jane@example.com",
        "phone": "1234567890",
        "skills": "python, sql",
        "experience_years": 3.0,
        "resume_text": "Jane Doe resume text",
    }
    candidate = create_candidate(db_session, data, resume_file_path="uploads/jane.pdf")

    assert candidate.id is not None
    fetched = get_candidate_by_id(db_session, candidate.id)
    assert fetched.email == "jane@example.com"


def test_get_all_candidates_returns_created_records(db_session):
    data = {
        "name": "Alex Kim",
        "email": "alex@example.com",
        "phone": None,
        "skills": "java",
        "experience_years": 2.0,
        "resume_text": "Alex Kim resume text",
    }
    create_candidate(db_session, data, resume_file_path="uploads/alex.pdf")

    all_candidates = get_all_candidates(db_session)
    assert len(all_candidates) == 1
    assert all_candidates[0].name == "Alex Kim"
