import os
from pathlib import Path


class Settings:
    """Centralized configuration loaded from environment variables."""

    def __init__(self) -> None:
        data_dir = Path(os.getenv("DATA_DIRECTORY", "data"))
        self.persist_directory = str(
            Path(os.getenv("CHROMA_DIRECTORY", data_dir / "chroma")).resolve()
        )

        self.chunk_size = int(os.getenv("CHUNK_SIZE", "800"))
        self.chunk_overlap = int(os.getenv("CHUNK_OVERLAP", "120"))
        self.embedding_model_name = os.getenv(
            "EMBEDDING_MODEL_NAME", "sentence-transformers/all-MiniLM-L6-v2"
        )
        self.ollama_model = os.getenv("OLLAMA_MODEL", "llama3")
        self.ollama_base_url = os.getenv(
            "OLLAMA_BASE_URL", "http://127.0.0.1:11434"
        )

        self.retrieval_top_k = int(os.getenv("RETRIEVAL_TOP_K", "4"))
        self.answer_temperature = float(os.getenv("ANSWER_TEMPERATURE", "0.1"))

    def ensure_directories(self) -> None:
        """Create directories that need to exist at runtime."""
        Path(self.persist_directory).mkdir(parents=True, exist_ok=True)


settings = Settings()
settings.ensure_directories()
