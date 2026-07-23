import pytest
import requests

from app.services import llm_service
from app.services.llm_service import generate_answer, LLMServiceError


class FakeResponse:
    def __init__(self, json_data, status_code=200):
        self._json_data = json_data
        self.status_code = status_code

    def raise_for_status(self):
        pass

    def json(self):
        return self._json_data


def test_generate_answer_uses_ollama_by_default(monkeypatch):
    monkeypatch.setattr(llm_service.settings, "LLM_PROVIDER", "ollama")
    monkeypatch.setattr(
        llm_service.requests,
        "post",
        lambda url, json, timeout: FakeResponse({"response": "Jane Doe is the best match."}),
    )

    answer = generate_answer("Who is the best candidate?")
    assert answer == "Jane Doe is the best match."


def test_generate_answer_raises_clear_error_when_ollama_not_running(monkeypatch):
    monkeypatch.setattr(llm_service.settings, "LLM_PROVIDER", "ollama")

    def raise_connection_error(*args, **kwargs):
        raise requests.exceptions.ConnectionError("connection refused")

    monkeypatch.setattr(llm_service.requests, "post", raise_connection_error)

    with pytest.raises(LLMServiceError, match="Ollama"):
        generate_answer("Who is the best candidate?")
