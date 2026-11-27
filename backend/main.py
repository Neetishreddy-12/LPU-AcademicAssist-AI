"""FastAPI application for LPU AcademicAssist AI.

Run (from the backend folder):  uvicorn main:app --reload --port 8000
"""
from __future__ import annotations

import logging
import re
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

from fastapi import FastAPI, File, HTTPException, UploadFile  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from pydantic import BaseModel, Field  # noqa: E402

from answer_generator import resolve_provider  # noqa: E402
from rag_pipeline import RAGPipeline  # noqa: E402
from sample_content import DEMO_LABEL, DOCUMENTS, SYLLABUS  # noqa: E402

log = logging.getLogger("lpu.api")
MAX_UPLOAD_MB = 25


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)
    top_k: int = Field(default=5, ge=1, le=10)


class ReindexRequest(BaseModel):
    chunk_size: int | None = Field(default=None, ge=20, le=2000)
    chunk_overlap: int | None = Field(default=None, ge=0, le=1000)


def bootstrap_samples(pipeline: RAGPipeline) -> None:
    """On first run, generate and index the fictional demonstration PDFs."""
    if pipeline.documents:
        return
    from generate_samples import generate_all

    log.info("Generating demonstration documents...")
    paths = {p.name: p for p in generate_all(pipeline.docs_dir)}
    for spec in DOCUMENTS:
        pipeline.ingest(paths[spec["filename"]], display_name=spec["filename"], sample=True, rebuild=False)
    pipeline._rebuild_index()
    pipeline._save()


def create_app(base_dir: str | Path | None = None, embedder=None, load_samples: bool = True) -> FastAPI:
    base = Path(base_dir) if base_dir else Path(__file__).parent

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.pipeline = RAGPipeline(base, embedder=embedder)
        if load_samples:
            bootstrap_samples(app.state.pipeline)
        yield

    app = FastAPI(title="LPU AcademicAssist AI", version="1.0.0", lifespan=lifespan)
    app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "https://lpu-academic-assist-ai.vercel.app",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

    def pipe() -> RAGPipeline:
        return app.state.pipeline

    @app.get("/health")
    def health():
        p = pipe()
        return {"status": "ok", "documents": len(p.documents), "chunks": len(p.chunks),
                "embedding_backend": p.embedder.name, "llm_provider": resolve_provider(),
                "answer_mode": "llm" if resolve_provider() != "none" else "extractive", "demo_notice": DEMO_LABEL}

    @app.post("/upload")
    def upload(files: list[UploadFile] = File(...)):
        results = []
        for f in files:
            original = Path(f.filename or "document.pdf").name
            if not original.lower().endswith(".pdf"):
                results.append({"name": original, "status": "error", "error": "Only PDF files are accepted."})
                continue
            data = f.file.read()
            if len(data) > MAX_UPLOAD_MB * 1024 * 1024:
                results.append({"name": original, "status": "error", "error": f"File exceeds {MAX_UPLOAD_MB} MB."})
                continue
            if not data.startswith(b"%PDF"):
                results.append({"name": original, "status": "error", "error": "File is not a valid PDF."})
                continue
            safe = re.sub(r"[^A-Za-z0-9._-]+", "_", original)
            stored = pipe().docs_dir / f"{uuid.uuid4().hex[:6]}_{safe}"
            stored.write_bytes(data)
            try:
                record = pipe().ingest(stored, display_name=original)
                results.append(record)
            except Exception as exc:
                stored.unlink(missing_ok=True)
                results.append({"name": original, "status": "error", "error": str(exc)})
        if results and all(r.get("status") == "error" for r in results):
            raise HTTPException(status_code=422, detail=results[0]["error"])
        return {"results": results}

    @app.post("/ask")
    def ask(req: AskRequest):
        return pipe().ask(req.question.strip(), top_k=req.top_k)

    @app.get("/documents")
    def documents():
        return {"documents": pipe().list_documents(), "settings": pipe().settings}

    @app.delete("/documents/{document_id}")
    def delete_document(document_id: str):
        if not pipe().delete_document(document_id):
            raise HTTPException(status_code=404, detail="Document not found")
        return {"deleted": document_id}

    @app.post("/reindex")
    def reindex(body: ReindexRequest | None = None):
        body = body or ReindexRequest()
        try:
            return pipe().reindex(body.chunk_size, body.chunk_overlap)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc))

    @app.get("/analytics")
    def analytics():
        return pipe().analytics()

    @app.get("/syllabus")
    def syllabus():
        return {**SYLLABUS, "demo_notice": DEMO_LABEL}

    return app


app = create_app()
