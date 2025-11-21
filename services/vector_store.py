from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List

from langchain_core.documents import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma


@dataclass
class ChunkingConfig:
    chunk_size: int
    chunk_overlap: int


class EmbeddingService:
    """Wrapper responsible for building HuggingFace embeddings once."""

    def __init__(self, model_name: str) -> None:
        self.model_name = model_name
        self._embedding = HuggingFaceEmbeddings(model_name=model_name)

    @property
    def embedding(self) -> HuggingFaceEmbeddings:
        return self._embedding


class VectorStoreService:
    """Persists chunks in Chroma and exposes retrieval helpers."""

    def __init__(
        self, persist_directory: str, embedding_service: EmbeddingService
    ) -> None:
        self._store = Chroma(
            persist_directory=persist_directory,
            embedding_function=embedding_service.embedding,
        )

    def add_documents(self, documents: Iterable[Document]) -> int:
        docs: List[Document] = [doc for doc in documents if doc.page_content.strip()]
        if not docs:
            return 0
        self._store.add_documents(docs)
        self._store.persist()
        return len(docs)

    def similarity_search(self, query: str, k: int) -> List[Document]:
        return self._store.similarity_search(query, k=k)


def build_text_splitter(config: ChunkingConfig) -> RecursiveCharacterTextSplitter:
    return RecursiveCharacterTextSplitter(
        chunk_size=config.chunk_size,
        chunk_overlap=config.chunk_overlap,
        separators=[
            "\n\n",
            "\n",
            ". ",
            "! ",
            "? ",
            ", ",
            " ",
            "",
        ],
    )
