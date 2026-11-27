# LPU AcademicAssist AI
*Find the Rule. Understand the Answer. Trust the Source.*

A Retrieval-Augmented Generation (RAG) app that answers questions about academic regulations and syllabus, with a document name and page number behind every answer.

> **All built-in documents are fictional DEMONSTRATION DATA.** They are not official LPU rules.

## How it works
PDF -> PyMuPDF text extraction -> cleaning -> paragraph-aware chunks (page + chunk id kept) -> Sentence-Transformers embeddings -> FAISS + BM25 -> weighted hybrid score -> LLM answer (or extractive fallback) -> citations to retrieved chunks only.

- If the evidence is weak, the app **refuses** instead of guessing (see `assess_support` in `backend/answer_generator.py`; thresholds `MIN_COVERAGE`, `MIN_SEMANTIC` are tunable).
- Citations are built from retrieved chunks; `[n]` markers that do not match a retrieved passage are stripped.
- With no API key, the **extractive fallback** shows exact sentences from the sources.

## 1. Backend (PowerShell, from the project root)
```powershell
cd backend
.\.venv\Scripts\Activate.ps1          # your existing venv; if blocked: Set-ExecutionPolicy -Scope Process Bypass
pip install -r requirements.txt       # adds python-multipart, python-dotenv, httpx, pytest to what you have
copy .env.example .env                # optional: add ANTHROPIC_API_KEY or OPENAI_API_KEY
uvicorn main:app --reload --port 8000
```
If your venv lives elsewhere (e.g. project root), activate that one instead.
On first start the 6 sample PDFs are generated into `backend/documents/` and indexed (the embedding model downloads once, ~90 MB).
API docs: http://localhost:8000/docs

## 2. Frontend (second PowerShell window, project root)
Back up your current `src` first, then copy this project's `src` files over it.
```powershell
npm run dev
```
Open http://localhost:5173. Optional: copy `.env.example` to `.env` to change the API URL.
`index.css` and `App.css` replace your existing styles; `main.tsx` is included in case yours differs.

## 3. Tests
```powershell
cd backend
python -m pytest -v
```
Covers PDF extraction, chunking, embeddings, FAISS, BM25, hybrid retrieval, citations, refusal, and API connectivity. Tests use an offline hashing embedder so no model download is needed.

## Enabling an LLM
Put one key in `backend/.env` (`ANTHROPIC_API_KEY` or `OPENAI_API_KEY`). Keys stay on the backend. `/health` shows `answer_mode`.

## Endpoints
`GET /health`, `POST /upload`, `POST /ask`, `GET /documents`, `DELETE /documents/{id}`, `POST /reindex`, `GET /analytics`, plus `GET /syllabus`.

## Notes and limits
- Scanned (image-only) PDFs have no OCR and are rejected with a clear message.
- If the embedding model cannot be downloaded, the app falls back to a lexical hashing embedder (shown in Analytics). It still works but paraphrased questions are more likely to be declined.
- Chunk size/overlap: Document Library page, or `CHUNK_SIZE` / `CHUNK_OVERLAP` in `.env`.
