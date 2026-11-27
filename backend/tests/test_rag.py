"""Tests for the LPU AcademicAssist RAG pipeline.

Pipeline-level tests use the offline hashing embedder, so they never download a model.
Tests that need PyMuPDF / FAISS / FastAPI are skipped automatically if those are not installed.
"""
import re

import numpy as np
import pytest

import rag_pipeline
from answer_generator import REFUSAL_MESSAGE
from document_processor import build_chunks, chunk_text, clean_text, extract_pages, strip_repeated_lines
from retrieval import BM25, Embedder, HashingEmbedder, HybridRetriever, tokenize
from sample_content import DOCUMENTS


def _page_text(md: str) -> str:
    lines = [line[2:] if line.startswith("# ") else line for line in md.split("\n") if line.strip()]
    return clean_text("\n".join(lines))


def fake_extract(path):
    spec = next(d for d in DOCUMENTS if d["filename"] == path.name)
    return [{"page": i, "text": _page_text(p)} for i, p in enumerate(spec["pages"], start=1)]


@pytest.fixture
def chunks():
    out = []
    for d in DOCUMENTS:
        pages = [{"page": i, "text": _page_text(p)} for i, p in enumerate(d["pages"], start=1)]
        out += build_chunks(pages, d["filename"][:4], d["filename"], 120, 30)
    return out


@pytest.fixture
def retriever(chunks):
    r = HybridRetriever(embedder=HashingEmbedder())
    r.build(chunks)
    return r


@pytest.fixture
def pipeline(tmp_path, monkeypatch):
    for key in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "LLM_PROVIDER"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setattr(rag_pipeline, "extract_pages", fake_extract)
    p = rag_pipeline.RAGPipeline(tmp_path, embedder=HashingEmbedder())
    for d in DOCUMENTS:
        f = p.docs_dir / d["filename"]
        f.write_bytes(b"%PDF-demo")
        p.ingest(f, display_name=d["filename"], sample=True, rebuild=False)
    p._rebuild_index()
    p._save()
    return p


# ------------------------------------------------------------------ 1. PDF text extraction
def test_pdf_text_extraction(tmp_path):
    fitz = pytest.importorskip("pymupdf", reason="PyMuPDF not installed")
    doc = fitz.open()
    for n in (1, 2, 3):
        page = doc.new_page()
        page.insert_textbox(fitz.Rect(50, 30, 500, 50), "RUNNING HEADER", fontsize=9)
        page.insert_textbox(fitz.Rect(50, 100, 500, 200),
                            f"Section {n}. Students need 75% attendance on page {n}.", fontsize=11)
    path = tmp_path / "t.pdf"
    doc.save(str(path))
    doc.close()
    pages = extract_pages(path)
    assert [p["page"] for p in pages] == [1, 2, 3]
    assert "75% attendance" in pages[0]["text"]
    assert all("RUNNING HEADER" not in p["text"] for p in pages)  # repeated header removed


def test_clean_text_and_header_stripping():
    assert clean_text("Hello   world\n\n\nPage 3 of 9\nattend-\nance") == "Hello world\nattendance"
    pages = [{"page": i, "text": f"HEADER\nbody {i}"} for i in (1, 2, 3)]
    assert all("HEADER" not in p["text"] for p in strip_repeated_lines(pages))


# ------------------------------------------------------------------ 2. chunking
def test_chunking_respects_size_overlap_and_metadata():
    text = "\n".join(f"Paragraph {i} " + "word " * 18 for i in range(12))
    chunks = chunk_text(text, chunk_size=60, overlap=25)
    assert len(chunks) > 1
    assert all(len(c.split()) <= 60 for c in chunks)
    for a, b in zip(chunks, chunks[1:]):  # overlap = shared trailing/leading paragraph
        assert set(a.split("\n")) & set(b.split("\n"))
    built = build_chunks([{"page": 4, "text": text}], "abc", "doc.pdf", 60, 25)
    assert all(c["page"] == 4 and c["document_name"] == "doc.pdf" for c in built)
    assert len({c["chunk_id"] for c in built}) == len(built)


def test_chunking_splits_long_paragraphs_and_validates():
    chunks = chunk_text("w " * 500, chunk_size=100, overlap=20)
    assert all(len(c.split()) <= 100 for c in chunks) and len(chunks) >= 5
    with pytest.raises(ValueError):
        chunk_text("x " * 50, chunk_size=50, overlap=50)
    with pytest.raises(ValueError):
        chunk_text("x " * 50, chunk_size=5, overlap=0)


# ------------------------------------------------------------------ 3. embeddings
def test_embedding_generation():
    emb = HashingEmbedder()
    texts = ["minimum attendance is 75 percent", "attendance minimum 75 percent", "lunar rover wheel design"]
    v = emb.encode(texts)
    assert v.shape == (3, emb.dim) and v.dtype == np.float32
    assert np.allclose(np.linalg.norm(v, axis=1), 1.0, atol=1e-5)
    assert float(v[0] @ v[1]) > float(v[0] @ v[2])
    assert np.array_equal(v, emb.encode(texts))


def test_sentence_transformer_embeddings_if_available():
    pytest.importorskip("sentence_transformers")
    emb = Embedder()
    if emb.name == "hashing-fallback":
        pytest.skip("Model could not be downloaded (offline)")
    v = emb.encode(["attendance requirement", "minimum presence in class", "banana bread recipe"])
    assert v.shape[0] == 3 and float(v[0] @ v[1]) > float(v[0] @ v[2])


# ------------------------------------------------------------------ 4. FAISS retrieval
def test_faiss_semantic_retrieval(retriever):
    pytest.importorskip("faiss")
    assert retriever.index is not None and retriever.index.ntotal == len(retriever.chunks)
    hits = retriever.semantic_search("late submission penalty per day", k=3)
    assert any("Assignment" in retriever.chunks[i]["document_name"] for i, _ in hits)


def test_semantic_search_ranking(retriever):
    hits = retriever.semantic_search("condonation of attendance shortage", k=3)
    assert hits and hits[0][1] >= hits[-1][1]
    assert "Attendance" in retriever.chunks[hits[0][0]]["document_name"]


# ------------------------------------------------------------------ 5. BM25
def test_bm25_keyword_retrieval(retriever):
    hits = retriever.bm25_search("condonation fee", k=3)
    top = retriever.chunks[hits[0][0]]
    assert "condonation" in top["text"].lower() and "Attendance" in top["document_name"]
    bm = BM25().fit([tokenize("apples and oranges"), tokenize("attendance rules")])
    s = bm.scores(tokenize("attendance"))
    assert s[1] > s[0] == 0


# ------------------------------------------------------------------ 6. hybrid retrieval
def test_hybrid_retrieval_scores_and_order(retriever):
    results = retriever.search("How is SGPA calculated?", top_k=4)
    assert 1 <= len(results) <= 4
    for r in results:
        assert {"semantic_score", "bm25_score", "hybrid_score", "document_name", "page", "chunk_id"} <= r.keys()
    assert [r["hybrid_score"] for r in results] == sorted((r["hybrid_score"] for r in results), reverse=True)
    assert "Grading" in results[0]["document_name"]
    assert HybridRetriever(embedder=HashingEmbedder()).search("anything") == []


# ------------------------------------------------------------------ 7. citation generation
def test_answer_cites_only_retrieved_sources(pipeline):
    res = pipeline.ask("What is the minimum attendance required to sit the end-term exam?")
    assert res["supported"] and res["mode"] == "extractive"
    assert "75%" in res["answer"]
    real = {(c["document_name"], c["page"]) for c in pipeline.chunks}
    assert all((s["document_name"], s["page"]) in real for s in res["sources"])
    cited = [s for s in res["sources"] if s["cited"]]
    assert cited and any("Attendance" in s["document_name"] for s in cited)
    marks = {int(n) for n in re.findall(r"\[(\d+)\]", res["answer"])}
    assert marks and marks <= {s["rank"] for s in res["sources"]}


# ------------------------------------------------------------------ 8. refusal
@pytest.mark.parametrize("q", ["What is the capital of France?",
                               "What is the hostel fee for first-year students?",
                               "Who won the cricket world cup?"])
def test_unsupported_questions_are_refused(pipeline, q):
    res = pipeline.ask(q)
    assert res["supported"] is False and res["mode"] == "refusal"
    assert res["answer"] == REFUSAL_MESSAGE
    assert res["confidence"]["label"] == "Low"


@pytest.mark.parametrize("q", ["How many credits are needed for the degree?",
                               "What are the grade points for A+?",
                               "What topics are in Unit 3 of Machine Learning?"])
def test_supported_questions_not_refused(pipeline, q):
    assert pipeline.ask(q)["supported"], q


def test_analytics_delete_and_reindex(pipeline):
    pipeline.ask("What is the late submission penalty?")
    pipeline.ask("What is the capital of France?")
    a = pipeline.analytics()
    assert a["usage"]["questions_asked"] == 2 and a["usage"]["questions_refused"] == 1
    assert a["corpus"]["total_documents"] == 6 and a["corpus"]["syllabus_courses"] == 5
    info = pipeline.reindex(chunk_size=60, chunk_overlap=10)
    assert info["chunks"] > a["corpus"]["total_chunks"]
    doc_id = next(iter(pipeline.documents))
    assert pipeline.delete_document(doc_id) and doc_id not in pipeline.documents
    assert all(c["document_id"] != doc_id for c in pipeline.chunks)


# ------------------------------------------------------------------ 9. API connectivity
def test_api_end_to_end(tmp_path, monkeypatch):
    pytest.importorskip("fastapi")
    pytest.importorskip("httpx")
    pytest.importorskip("multipart")
    fitz = pytest.importorskip("pymupdf")
    from fastapi.testclient import TestClient
    from main import create_app

    for key in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "LLM_PROVIDER"):
        monkeypatch.delenv(key, raising=False)
    doc = fitz.open()
    page = doc.new_page()
    page.insert_textbox(
        fitz.Rect(50, 60, 540, 300),
        "Library rules. Students may borrow at most 5 books for 14 days. "
        "A fine of INR 2 per day applies to late returns.", fontsize=11)
    pdf = tmp_path / "library.pdf"
    doc.save(str(pdf))

    app = create_app(tmp_path / "app", embedder=HashingEmbedder(), load_samples=False)
    with TestClient(app) as client:
        assert client.get("/health").json()["status"] == "ok"
        with open(pdf, "rb") as fh:
            up = client.post("/upload", files=[("files", ("library.pdf", fh, "application/pdf"))])
        assert up.status_code == 200 and up.json()["results"][0]["status"] == "indexed"
        doc_id = up.json()["results"][0]["id"]
        assert client.post("/upload", files=[("files", ("x.txt", b"hi", "text/plain"))]).status_code == 422

        ans = client.post("/ask", json={"question": "How many books can a student borrow?"}).json()
        assert ans["supported"] and ans["sources"][0]["document_name"] == "library.pdf"
        assert ans["sources"][0]["page"] == 1
        refuse = client.post("/ask", json={"question": "What is the capital of France?"}).json()
        assert refuse["mode"] == "refusal"

        assert client.get("/documents").json()["documents"][0]["id"] == doc_id
        assert client.post("/reindex", json={"chunk_size": 50, "chunk_overlap": 10}).status_code == 200
        assert client.get("/analytics").json()["usage"]["questions_asked"] == 2
        assert client.delete(f"/documents/{doc_id}").status_code == 200
        assert client.delete(f"/documents/{doc_id}").status_code == 404
