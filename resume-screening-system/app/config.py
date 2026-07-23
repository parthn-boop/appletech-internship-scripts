import os

# Fixes: "Detected incompatible Protobuf Gencode/Runtime versions" — happens
# because different installed packages (transformers/onnxruntime/chromadb vs
# streamlit) pull in different protobuf versions. The pure-Python protobuf
# implementation is more lenient about this mismatch than the compiled one.
# Must be set before any protobuf-dependent library (transformers, chromadb,
# onnxruntime, etc.) gets imported anywhere in the app.
os.environ.setdefault("PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION", "python")

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    All configuration is driven from environment variables / .env file.
    This keeps the app "configuration-driven" instead of hardcoding values.
    """

    # Database
    DATABASE_URL: str = "sqlite:///./resume_screening.db"

    # File storage
    UPLOAD_DIR: str = "./uploads"

    # Vector DB
    CHROMA_PERSIST_DIR: str = "./chroma_db"
    CHROMA_COLLECTION_NAME: str = "candidate_embeddings"

    # Embeddings
    EMBEDDING_MODEL_NAME: str = "all-MiniLM-L6-v2"

    # LLM
    # "ollama"            -> free, local, no API key (default). Requires Ollama running locally.
    # "huggingface_local" -> free, local, no API key. Runs a small model in-process via transformers.
    # "openai"            -> requires OPENAI_API_KEY.
    LLM_PROVIDER: str = "ollama"

    # Used when LLM_PROVIDER=ollama
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL_NAME: str = "llama3.2"  # also try "mistral", "gemma", "tinyllama"

    # Used when LLM_PROVIDER=huggingface_local
    LOCAL_LLM_MODEL_NAME: str = "google/flan-t5-small"

    # Used when LLM_PROVIDER=openai
    OPENAI_API_KEY: str = ""

    # Logging
    LOG_LEVEL: str = "INFO"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
