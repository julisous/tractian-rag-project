from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.concurrency import iterate_in_threadpool, run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from services.rag_pipeline import rag_pipeline
from utils.schemas import AnswerResponse, DocumentUploadResponse, QuestionRequest

app = FastAPI(
    title="Tractian RAG API",
    description="Upload PDFs and ask contextual questions using LangChain",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).parent
STATIC_DIR = BASE_DIR / "static"
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
def serve_frontend() -> FileResponse:
    index_path = STATIC_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="Frontend não encontrado.")
    return FileResponse(index_path)


@app.get("/health")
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


@app.post(
    "/question/stream",
    summary="Perguntar algo e receber tokens em streaming",
)
async def ask_question_stream(payload: QuestionRequest) -> StreamingResponse:
    generator = rag_pipeline.answer_stream(payload.question)

    async def event_stream():
        async for event in iterate_in_threadpool(generator):
            yield json.dumps(event, ensure_ascii=False).encode("utf-8") + b"\n"

    return StreamingResponse(event_stream(), media_type="application/json")
