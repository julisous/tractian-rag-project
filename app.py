from __future__ import annotations

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware

from services.rag_pipeline import rag_pipeline
from utils.schemas import AnswerResponse, DocumentUploadResponse, QuestionRequest

app = FastAPI(
    title="Tractian RAG API",
    description="Upload PDFs and ask contextual questions using LangChain.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def healthcheck() -> dict:
    return {"message": "RAG API is running"}


@app.post(
    "/documents",
    response_model=DocumentUploadResponse,
    summary="Upload PDFs to be indexed",
)
async def upload_documents(files: list[UploadFile] = File(...)) -> DocumentUploadResponse:
    if not files:
        raise HTTPException(status_code=400, detail="Envie pelo menos um PDF.")

    try:
        stats = await run_in_threadpool(rag_pipeline.ingest, files)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return DocumentUploadResponse(
        message="Documents processed successfully",
        documents_indexed=stats.documents_indexed,
        total_chunks=stats.total_chunks,
    )


@app.post(
    "/question",
    response_model=AnswerResponse,
    summary="Perguntar algo sobre os PDFs enviados",
)
async def ask_question(payload: QuestionRequest) -> AnswerResponse:
    result = await run_in_threadpool(rag_pipeline.answer, payload.question)
    return AnswerResponse(**result)
