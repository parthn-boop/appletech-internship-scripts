from functools import lru_cache

import requests

from app.config import settings
from app.logger import get_logger

logger = get_logger(__name__)


class LLMServiceError(Exception):
    """Raised when answer generation fails."""


@lru_cache(maxsize=1)
def _get_local_pipeline():
    try:
        from transformers import pipeline
        logger.info(f"Loading local LLM: {settings.LOCAL_LLM_MODEL_NAME}")
        return pipeline("text2text-generation", model=settings.LOCAL_LLM_MODEL_NAME)
    except Exception as exc:
        logger.error(f"Failed to load local LLM: {exc}")
        raise LLMServiceError("Local language model could not be loaded") from exc


def _generate_with_openai(prompt: str) -> str:
    try:
        from openai import OpenAI
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
        )
        return response.choices[0].message.content.strip()
    except Exception as exc:
        logger.error(f"OpenAI generation failed: {exc}")
        raise LLMServiceError("OpenAI request failed") from exc


def _generate_with_ollama(prompt: str) -> str:
    """
    Calls a locally running Ollama server. No API key needed.
    Requires Ollama installed and running (`ollama serve`) with the model
    already pulled (e.g. `ollama pull llama3.2`).
    """
    try:
        response = requests.post(
            f"{settings.OLLAMA_BASE_URL}/api/generate",
            json={
                "model": settings.OLLAMA_MODEL_NAME,
                "prompt": prompt,
                "stream": False,
            },
            timeout=120,
        )
        response.raise_for_status()
        return response.json()["response"].strip()
    except requests.exceptions.ConnectionError as exc:
        logger.error(f"Could not reach Ollama at {settings.OLLAMA_BASE_URL}: {exc}")
        raise LLMServiceError(
            "Could not connect to Ollama. Make sure it's installed and running "
            "('ollama serve') and that the model has been pulled "
            f"('ollama pull {settings.OLLAMA_MODEL_NAME}')."
        ) from exc
    except Exception as exc:
        logger.error(f"Ollama generation failed: {exc}")
        raise LLMServiceError("Ollama request failed") from exc


def _generate_with_local_model(prompt: str) -> str:
    try:
        generator = _get_local_pipeline()
        output = generator(prompt, max_new_tokens=150)
        return output[0]["generated_text"].strip()
    except LLMServiceError:
        raise
    except Exception as exc:
        logger.error(f"Local LLM generation failed: {exc}")
        raise LLMServiceError("Local language model generation failed") from exc


def generate_answer(prompt: str) -> str:
    """
    Generates an answer using whichever provider is configured in .env:
    LLM_PROVIDER=ollama            -> free, local, via Ollama server (default, no key needed)
    LLM_PROVIDER=huggingface_local -> free, local, runs in-process via transformers
    LLM_PROVIDER=openai            -> requires OPENAI_API_KEY
    """
    if settings.LLM_PROVIDER == "openai" and settings.OPENAI_API_KEY:
        return _generate_with_openai(prompt)
    if settings.LLM_PROVIDER == "huggingface_local":
        return _generate_with_local_model(prompt)
    return _generate_with_ollama(prompt)
