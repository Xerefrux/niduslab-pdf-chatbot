from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.answering import AnswerService
from app.config import ROOT_DIR, settings
from app.corpus import load_curated
from app.retrieval import LocalVectorStore
from app.schemas import AskRequest, AskResponse

logger = logging.getLogger(__name__)

store = LocalVectorStore()
service: AnswerService | None = None
index_error: str | None = None


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    global service, index_error

    try:
        if store.has_index:
            store.load()
        else:
            store.build(force=True)
        service = AnswerService(store)
        index_error = None
    except Exception as exc:
        service = None
        index_error = type(exc).__name__
        logger.exception("Could not initialise the reference-book search index")

    yield


app = FastAPI(
    title="NidusLab PDF Chatbot",
    version="1.1.0",
    description="A source-grounded chatbot for Machine Learning Essentials.",
    lifespan=lifespan,
)


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(ROOT_DIR / "web/index.html")


app.mount("/static", StaticFiles(directory=ROOT_DIR / "web"), name="static")


@app.get("/health")
def health() -> dict[str, object]:
    ready = service is not None
    return {
        "status": "ok" if ready else "not_ready",
        "indexed_chunks": len(store.chunks),
        "llm": "gemini" if settings.gemini_api_key else "local evidence mode",
        "llm_model": settings.gemini_model if settings.gemini_api_key else None,
        "error": "Search index initialization failed." if index_error else None,
    }


@app.post("/ask", response_model=AskResponse)
async def ask(payload: AskRequest) -> dict[str, object]:
    if service is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "The reference book is not indexed. Add the PDF to data/reference "
                "and run scripts/build_index.py."
            ),
        )
    return await service.ask(payload.question)


@app.get("/source/{source_type}/{label}")
def source_detail(source_type: str, label: str) -> dict[str, object]:
    try:
        curated = load_curated()
    except (OSError, ValueError, KeyError) as exc:
        logger.exception("Could not read curated source metadata")
        raise HTTPException(
            status_code=500,
            detail="Could not load source metadata.",
        ) from exc

    records = {
        "table": curated["tables"],
        "figure": curated["figures"],
    }.get(source_type)
    if records is None:
        raise HTTPException(status_code=404, detail="Source type not found.")

    for record in records:
        if record["label"] == label:
            return record

    raise HTTPException(status_code=404, detail="Source label not found.")
