import numpy as np
import pytest

from app.services import embedding_service
from app.services.embedding_service import embed_text, EmbeddingServiceError


class FakeModel:
    def encode(self, text, convert_to_numpy=True):
        return np.array([0.1, 0.2, 0.3])


def test_embed_text_returns_list(monkeypatch):
    embedding_service._get_model.cache_clear()
    monkeypatch.setattr(embedding_service, "_get_model", lambda: FakeModel())

    vector = embed_text("Python developer with FastAPI experience")

    assert isinstance(vector, list)
    assert vector == [0.1, 0.2, 0.3]


def test_embed_text_rejects_empty_string():
    with pytest.raises(EmbeddingServiceError):
        embed_text("   ")
