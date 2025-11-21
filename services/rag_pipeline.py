from __future__ import annotations

import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, Iterator, List, Sequence

from fastapi import UploadFile
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.chat_models import ChatOllama

from services.docling_extrator import DoclingExtractor, DocumentExtractionError
from services.vector_store import (
    ChunkingConfig,
    EmbeddingService,
    VectorStoreService,
    build_text_splitter,
)
from utils.settings import settings


@dataclass
class IngestionResult:
    documents_indexed: int = 0
    total_chunks: int = 0


class RAGPipeline:
    """Extraction, storage, retrieval, and answer generation."""

    def __init__(self) -> None:
        self._extractor = DoclingExtractor()
        embedding_service = EmbeddingService(settings.embedding_model_name)
        self._vector_store = VectorStoreService(
            persist_directory=settings.persist_directory,
            embedding_service=embedding_service,
        )
        self._text_splitter = build_text_splitter(
            ChunkingConfig(
                chunk_size=settings.chunk_size,
                chunk_overlap=settings.chunk_overlap,
            )
        )
        self._llm = ChatOllama(
            model=settings.ollama_model,
            temperature=settings.answer_temperature,
            base_url=settings.ollama_base_url,
        )
        self._prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    (
                        "Responda sempre em português brasileiro."
                        "Você é um assistente que responde sobre documentos"
                        "utilizando apenas o contexto fornecido. Seja objetivo (máximo "
                        "de 5 frases) e cite o chunk de origem quando possível."
                    ),
                ),
                (
                    "human",
                    (
                        "Pergunta: {question}\n"
                        "Conteúdo:\n"
                        "{context}\n\n"
                        "Se a resposta não estiver no conteúdo, responda "
                        "com 'Ainda não existem documentos indexados com a resposta.'"
                    ),
                ),
            ]
        )
        self._answer_chain = self._prompt | self._llm | StrOutputParser()

    def ingest(self, files: Sequence[UploadFile]) -> IngestionResult:
        stats = IngestionResult()
        for file in files:
            text = self._extract_from_upload(file)
            metadata = {"source": file.filename or "document.pdf"}
            chunks = self._text_splitter.create_documents(
                texts=[text], metadatas=[metadata]
            )
            for idx, chunk in enumerate(chunks):
                chunk.metadata["chunk"] = idx
            stored = self._vector_store.add_documents(chunks)
            if stored:
                stats.documents_indexed += 1
                stats.total_chunks += stored
        return stats

    def answer(self, question: str) -> dict:
        docs = self._retrieve(question)
        if not docs:
            return {
                "answer": "Ainda não existem documentos indexados com a resposta.",
                "references": [],
            }
        context = self._format_context(docs)
        answer = self._answer_chain.invoke({"question": question, "context": context})
        return {
            "answer": answer.strip(),
            "references": [self._build_reference(doc) for doc in docs],
        }

    def answer_stream(self, question: str) -> Iterator[Dict[str, object]]:
        docs = self._retrieve(question)
        if not docs:
            yield {
                "type": "token",
                "content": "Ainda não existem documentos indexados com a resposta.",
            }
            yield {"type": "references", "content": []}
            return

        references = [self._build_reference(doc) for doc in docs]
        context = self._format_context(docs)
        messages = self._prompt.format_messages(
            question=question, context=context
        )

        for chunk in self._llm.stream(messages):
            text = self._extract_chunk_text(chunk)
            if text:
                yield {"type": "token", "content": text}

        yield {"type": "references", "content": references}

    def _extract_from_upload(self, upload_file: UploadFile) -> str:
        suffix = Path(upload_file.filename or "").suffix or ".pdf"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            shutil.copyfileobj(upload_file.file, tmp)
            tmp_path = Path(tmp.name)
        try:
            return self._extractor.extract_text(tmp_path)
        except DocumentExtractionError as exc:
            raise ValueError(f"Falha ao processar {upload_file.filename}: {exc}") from exc
        finally:
            tmp_path.unlink(missing_ok=True)
            upload_file.file.seek(0)

    def _retrieve(self, question: str) -> List[Document]:
        return self._vector_store.similarity_search(
            query=question, k=settings.retrieval_top_k
        )

    def _format_context(self, docs: Iterable[Document]) -> str:
        formatted: List[str] = []
        for doc in docs:
            source = doc.metadata.get("source", "documento")
            chunk_idx = doc.metadata.get("chunk", "?")
            formatted.append(f"[{source} - chunk {chunk_idx}]\n{doc.page_content}")
        return "\n\n".join(formatted)

    def _build_reference(self, doc: Document) -> str:
        source = doc.metadata.get("source", "documento")
        chunk_idx = doc.metadata.get("chunk", "?")
        snippet = doc.page_content.strip().replace("\n", " ")
        snippet = (snippet[:220] + "...") if len(snippet) > 220 else snippet
        return f"{source} (chunk {chunk_idx}): {snippet}"

    def _extract_chunk_text(self, chunk) -> str:
        content = getattr(chunk, "content", "")
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            parts = []
            for item in content:
                if isinstance(item, dict):
                    value = item.get("text") or item.get("content")
                    if value:
                        parts.append(value)
                elif isinstance(item, str):
                    parts.append(item)
            return "".join(parts)
        return str(content) if content else ""


rag_pipeline = RAGPipeline()
