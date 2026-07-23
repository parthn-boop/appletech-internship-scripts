import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db

TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="function", autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(monkeypatch):
    """
    A TestClient with the expensive ML calls (embeddings, vector DB) mocked out,
    so API tests run fast and don't require downloading real models.
    """
    import app.routers.resume as resume_router
    import app.routers.match as match_router

    monkeypatch.setattr(resume_router, "embed_text", lambda text: [0.1, 0.2, 0.3])
    monkeypatch.setattr(resume_router, "upsert_candidate_embedding", lambda **kwargs: None)
    monkeypatch.setattr(
        match_router,
        "rank_candidates_for_job",
        lambda description, top_k: [
            {"candidate_id": 1, "metadata": {"name": "Test Candidate", "skills": "python"}, "score": 0.87}
        ],
    )

    return TestClient(app)
