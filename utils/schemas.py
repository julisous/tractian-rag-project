from __future__ import annotations

from pydantic import BaseModel, Field


class QuestionRequest(BaseModel):
    question: str = Field(..., min_length=3, description="Pergunta do usuário.")


class AnswerResponse(BaseModel):
    answer: str
    references: list[str]


class DocumentUploadResponse(BaseModel):
    message: str
    documents_indexed: int
    total_chunks: int
