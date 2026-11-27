"""Orchestrates ingestion, indexing, asking and analytics. State is persisted as JSON in data/."""
from __future__ import annotations

import json
import os
import threading
import time
import uuid
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

from answer_generator import NO_DOCS_MESSAGE, generate_answer, resolve_provider
from document_processor import build_chunks, extract_pages, file_stem_title, infer_category
from retrieval import Embedder, HybridRetriever
from sample_content import SYLLABUS


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class RAGPipeline:
    def __init__(self, base_dir, embedder=None):
        self.base_dir = Path(base_dir)
        self.docs_dir = self.base_dir / "documents"
        self.data_dir = self.base_dir / "data"
        self.docs_dir.mkdir(parents=True, exist_ok=True)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.registry_path = self.data_dir / "documents.json"
        self.chunks_path = self.data_dir / "chunks.json"
        self.log_path = self.data_dir / "query_log.jsonl"
        self.lock = threading.RLock()
        self.settings = {
            "chunk_size": int(os.getenv("CHUNK_SIZE", 180)),
            "chunk_overlap": int(os.getenv("CHUNK_OVERLAP", 40)),
        }
        self.embedder = embedder or Embedder()
        self.retriever = HybridRetriever(self.embedder)
        self.documents: dict[str, dict] = self._load(self.registry_path, {})
        self.chunks: list[dict] = self._load(self.chunks_path, [])
        self.retriever.build(self.chunks)

    # ------------------------------------------------------------------ persistence
    @staticmethod
    def _load(path: Path, default):
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError):
            return default

    def _save(self) -> None:
        self.registry_path.write_text(json.dumps(self.documents, indent=2), encoding="utf-8")
        self.chunks_path.write_text(json.dumps(self.chunks), encoding="utf-8")

    def _rebuild_index(self) -> None:
        self.retriever.build(self.chunks)

    # ------------------------------------------------------------------ documents
    def ingest(self, pdf_path, display_name: str | None = None, sample: bool = False,
               doc_id: str | None = None, rebuild: bool = True) -> dict:
        """Extract, clean, chunk and index one PDF. Raises ValueError if it has no extractable text."""
        pdf_path = Path(pdf_path)
        name = display_name or pdf_path.name
        doc_id = doc_id or uuid.uuid4().hex[:8]
        pages = extract_pages(pdf_path)
        if not pages:
            raise ValueError("No extractable text found. Scanned/image-only PDFs are not supported (no OCR).")
        chunks = build_chunks(pages, doc_id, name, self.settings["chunk_size"], self.settings["chunk_overlap"])
        with self.lock:
            self.chunks = [c for c in self.chunks if c["document_id"] != doc_id] + chunks
            record = {
                "id": doc_id, "name": name, "filename": pdf_path.name, "category": infer_category(name),
                "sample": sample, "status": "indexed", "pages": len(pages), "chunks": len(chunks),
                "size_bytes": pdf_path.stat().st_size, "uploaded_at": self.documents.get(doc_id, {}).get("uploaded_at", _now()),
                "indexed_at": _now(), "error": None,
            }
            self.documents[doc_id] = record
            if rebuild:
                self._rebuild_index()
                self._save()
        return record

    def list_documents(self) -> list[dict]:
        return sorted(self.documents.values(), key=lambda d: d["uploaded_at"], reverse=True)

    def delete_document(self, doc_id: str) -> bool:
        with self.lock:
            record = self.documents.pop(doc_id, None)
            if not record:
                return False
            self.chunks = [c for c in self.chunks if c["document_id"] != doc_id]
            path = self.docs_dir / record["filename"]
            if path.exists():
                path.unlink()
            self._rebuild_index()
            self._save()
            return True

    def reindex(self, chunk_size: int | None = None, chunk_overlap: int | None = None) -> dict:
        """Re-extract every stored PDF with the (optionally new) chunk settings and rebuild FAISS + BM25."""
        new_size = chunk_size or self.settings["chunk_size"]
        new_overlap = self.settings["chunk_overlap"] if chunk_overlap is None else chunk_overlap
        from document_processor import chunk_text  # validates the settings before touching any state
        chunk_text("validation " * 25, new_size, new_overlap)
        t0 = time.perf_counter()
        with self.lock:
            self.settings.update(chunk_size=new_size, chunk_overlap=new_overlap)
            self.chunks = []
            for doc_id, record in list(self.documents.items()):
                path = self.docs_dir / record["filename"]
                try:
                    if not path.exists():
                        raise FileNotFoundError("PDF file is missing from the documents folder")
                    pages = extract_pages(path)
                    if not pages:
                        raise ValueError("No extractable text found")
                    chunks = build_chunks(pages, doc_id, record["name"], new_size, new_overlap)
                    self.chunks.extend(chunks)
                    record.update(status="indexed", pages=len(pages), chunks=len(chunks), indexed_at=_now(), error=None)
                except Exception as exc:
                    record.update(status="error", chunks=0, error=str(exc))
            self._rebuild_index()
            self._save()
        return {"documents": len(self.documents), "chunks": len(self.chunks), "settings": self.settings,
                "seconds": round(time.perf_counter() - t0, 2)}

    # ------------------------------------------------------------------ asking
    def ask(self, question: str, top_k: int = 5) -> dict:
        t0 = time.perf_counter()
        results = self.retriever.search(question, top_k=top_k)
        retrieval_ms = round((time.perf_counter() - t0) * 1000, 1)
        if not self.chunks:
            out = {"answer": NO_DOCS_MESSAGE, "mode": "refusal", "supported": False, "cited": set(),
                   "assessment": {"supported": False, "confidence": 0, "label": "None", "coverage": 0.0, "top_semantic": 0.0},
                   "llm_error": None}
        else:
            out = generate_answer(question, results, retriever=self.retriever)
        total_ms = round((time.perf_counter() - t0) * 1000, 1)

        sources = [{
            "rank": r["rank"], "chunk_id": r["chunk_id"], "document_id": r["document_id"],
            "document_name": r["document_name"], "page": r["page"], "text": r["text"],
            "semantic_score": r["semantic_score"], "bm25_score": r["bm25_score"],
            "hybrid_score": r["hybrid_score"], "cited": r["rank"] in out["cited"],
        } for r in results]
        a = out["assessment"]
        response = {
            "question": question, "answer": out["answer"], "mode": out["mode"], "supported": out["supported"],
            "confidence": {"score": a["confidence"], "label": a["label"] if out["supported"] else "Low",
                           "keyword_coverage": a["coverage"], "top_semantic": a["top_semantic"]},
            "sources": sources, "llm_error": out["llm_error"],
            "timing": {"retrieval_ms": retrieval_ms, "total_ms": total_ms},
        }
        self._log_query(response)
        return response

    def _log_query(self, r: dict) -> None:
        entry = {
            "ts": _now(), "question": r["question"], "mode": r["mode"], "supported": r["supported"],
            "confidence": r["confidence"]["score"], "retrieval_ms": r["timing"]["retrieval_ms"],
            "total_ms": r["timing"]["total_ms"], "n_sources": len(r["sources"]),
            "top_hybrid": r["sources"][0]["hybrid_score"] if r["sources"] else 0.0,
            "docs": [{"name": s["document_name"], "page": s["page"]} for s in r["sources"] if s["cited"]],
        }
        with self.lock, self.log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")

    # ------------------------------------------------------------------ analytics
    def _read_log(self, limit: int = 5000) -> list[dict]:
        try:
            lines = self.log_path.read_text(encoding="utf-8").splitlines()[-limit:]
        except FileNotFoundError:
            return []
        out = []
        for line in lines:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return out

    def analytics(self) -> dict:
        log = self._read_log()
        indexed = [d for d in self.documents.values() if d["status"] == "indexed"]
        has_syllabus = any(d["category"] == "Syllabus" for d in indexed)
        answered = [q for q in log if q["supported"]]
        refused = [q for q in log if not q["supported"]]

        def avg(rows, key):
            return round(sum(r[key] for r in rows) / len(rows), 2) if rows else 0.0

        today = datetime.now(timezone.utc).date()
        per_day: dict[str, int] = defaultdict(int)
        for q in log:
            per_day[q["ts"][:10]] += 1
        by_day = [{"date": (today - timedelta(days=i)).isoformat()[5:],
                   "questions": per_day.get((today - timedelta(days=i)).isoformat(), 0)} for i in range(6, -1, -1)]

        usage = Counter()
        for q in log:
            for name in {d["name"] for d in q["docs"]}:
                usage[name] += 1
        dist = Counter()
        for q in log:
            dist["Refused" if not q["supported"] else "High" if q["confidence"] >= 70 else "Medium" if q["confidence"] >= 45 else "Low"] += 1

        return {
            "corpus": {
                "total_documents": len(self.documents), "indexed_documents": len(indexed),
                "total_chunks": len(self.chunks),
                "syllabus_courses": len(SYLLABUS["courses"]) if has_syllabus else 0,
                "regulations_indexed": len([d for d in indexed if d["category"] != "Syllabus"]),
            },
            "usage": {
                "questions_asked": len(log), "questions_answered": len(answered), "questions_refused": len(refused),
                "refusal_rate": round(100 * len(refused) / len(log), 1) if log else 0.0,
                "avg_confidence": avg(answered, "confidence"),
            },
            "retrieval": {
                "avg_retrieval_ms": avg(log, "retrieval_ms"), "avg_total_ms": avg(log, "total_ms"),
                "avg_top_hybrid_score": avg(log, "top_hybrid"), "avg_sources": avg(log, "n_sources"),
                "modes": dict(Counter(q["mode"] for q in log)),
            },
            "questions_by_day": by_day,
            "document_usage": [{"name": n, "count": c} for n, c in usage.most_common(8)],
            "confidence_distribution": [{"name": k, "value": dist.get(k, 0)} for k in ("High", "Medium", "Low", "Refused")],
            "latency": [{"n": i + 1, "retrieval_ms": q["retrieval_ms"], "total_ms": q["total_ms"]} for i, q in enumerate(log[-20:])],
            "recent": [{"question": q["question"], "ts": q["ts"], "confidence": q["confidence"], "supported": q["supported"], "mode": q["mode"]}
                       for q in reversed(log[-8:])],
            "system": {"embedding_backend": self.embedder.name, "llm_provider": resolve_provider(),
                       "chunk_size": self.settings["chunk_size"], "chunk_overlap": self.settings["chunk_overlap"],
                       "faiss": self.retriever.index is not None},
        }
