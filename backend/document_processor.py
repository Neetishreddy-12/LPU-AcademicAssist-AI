"""PDF text extraction, cleaning and chunking."""
from __future__ import annotations

import math
import re
from collections import Counter
from pathlib import Path

MIN_CHUNK_SIZE = 20


def _open_pdf(path):
    try:
        import pymupdf as fitz  # PyMuPDF >= 1.24.3
    except ImportError:  # pragma: no cover
        import fitz
    return fitz.open(str(path))


def clean_text(text: str) -> str:
    """Normalise whitespace, repair hyphenated line breaks, drop page-number lines."""
    text = text.replace("\x00", " ").replace("\u00ad", "")
    text = re.sub(r"(\w)-\s*\n\s*(?=[a-z])", r"\1", text)
    lines = []
    for line in text.split("\n"):
        line = re.sub(r"[ \t\u00a0]+", " ", line).strip()
        if not line or re.fullmatch(r"(page\s+)?\d+(\s*(of|/)\s*\d+)?", line, flags=re.I):
            continue
        lines.append(line)
    return "\n".join(lines)


def strip_repeated_lines(pages: list[dict]) -> list[dict]:
    """Remove running headers/footers: lines repeated on most pages of a document."""
    if len(pages) < 2:
        return pages
    threshold = max(2, math.ceil(0.6 * len(pages)))
    counts = Counter(line for p in pages for line in set(p["text"].split("\n")))
    repeated = {line for line, n in counts.items() if n >= threshold}
    out = []
    for p in pages:
        kept = "\n".join(line for line in p["text"].split("\n") if line not in repeated)
        if kept.strip():
            out.append({"page": p["page"], "text": kept})
    return out


def extract_pages(pdf_path) -> list[dict]:
    """Return [{'page': 1-based page number, 'text': cleaned text}] for every non-empty page.

    Each PDF text block becomes one paragraph (line) so the chunker can respect structure.
    """
    pages = []
    with _open_pdf(pdf_path) as doc:
        for number, page in enumerate(doc, start=1):
            paragraphs = []
            for block in page.get_text("blocks", sort=True):
                if len(block) > 6 and block[6] != 0:  # skip image blocks
                    continue
                paragraphs.append(re.sub(r"\s*\n\s*", " ", block[4]))
            text = clean_text("\n".join(paragraphs))
            if text:
                pages.append({"page": number, "text": text})
    return strip_repeated_lines(pages)


def _word_count(s: str) -> int:
    return len(s.split())


def chunk_text(text: str, chunk_size: int = 180, overlap: int = 40) -> list[str]:
    """Paragraph-aware chunking. chunk_size / overlap are measured in words."""
    if chunk_size < MIN_CHUNK_SIZE:
        raise ValueError(f"chunk_size must be at least {MIN_CHUNK_SIZE} words")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("chunk_overlap must be >= 0 and smaller than chunk_size")

    units: list[str] = []
    for para in (p for p in text.split("\n") if p.strip()):
        words = para.split()
        if len(words) <= chunk_size:
            units.append(para)
            continue
        step = chunk_size - overlap
        for start in range(0, len(words), step):
            units.append(" ".join(words[start:start + chunk_size]))
            if start + chunk_size >= len(words):
                break

    chunks: list[str] = []
    current: list[str] = []
    current_words = 0
    for unit in units:
        n = _word_count(unit)
        if current and current_words + n > chunk_size:
            chunks.append("\n".join(current))
            carry, carried = [], 0
            for prev in reversed(current):  # carry trailing paragraphs as overlap
                pn = _word_count(prev)
                if carried + pn > overlap:
                    break
                carry.insert(0, prev)
                carried += pn
            while carry and carried + n > chunk_size:
                carried -= _word_count(carry.pop(0))
            current, current_words = carry, carried
        current.append(unit)
        current_words += n
    if current:
        chunks.append("\n".join(current))
    return chunks


def build_chunks(pages: list[dict], doc_id: str, doc_name: str,
                 chunk_size: int = 180, overlap: int = 40) -> list[dict]:
    """Chunk every page, keeping document metadata, page number and a stable chunk id."""
    chunks = []
    for page in pages:
        for i, text in enumerate(chunk_text(page["text"], chunk_size, overlap)):
            chunks.append({
                "chunk_id": f"{doc_id}-p{page['page']}-c{i}",
                "document_id": doc_id,
                "document_name": doc_name,
                "page": page["page"],
                "text": text,
            })
    return chunks


def infer_category(name: str) -> str:
    n = name.lower()
    for key, label in [("syllabus", "Syllabus"), ("attend", "Attendance"), ("exam", "Examination"),
                       ("grad", "Grading"), ("cgpa", "Grading"), ("assign", "Guidelines"),
                       ("regulation", "Regulations")]:
        if key in n:
            return label
    return "General"


def file_stem_title(filename: str) -> str:
    stem = Path(filename).stem.replace("_DEMO", "").replace("_", " ").replace("-", " ")
    return re.sub(r"\s+", " ", stem).strip()
