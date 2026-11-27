"""Grounded answer generation: LLM when a key is configured, extractive fallback otherwise."""
from __future__ import annotations

import json
import logging
import os
import re
import urllib.request

from retrieval import _stem, tokenize

log = logging.getLogger("lpu.answer")

REFUSAL_MESSAGE = (
    "The available documents do not contain sufficient information to answer this question. "
    "Try rephrasing it, or upload the relevant document in the Document Library."
)
NO_DOCS_MESSAGE = "No documents are indexed yet. Upload a PDF in the Document Library first."
INSUFFICIENT_MARKER = "INSUFFICIENT_INFORMATION"

# Words that appear in almost every academic question and say nothing about the topic.
GENERIC_TERMS = {_stem(w) for w in (
    "policy", "policies", "rule", "rules", "regulation", "regulations", "guideline", "guidelines", "student",
    "students", "university", "lpu", "document", "documents", "academic", "course", "courses", "many", "much",
    "allowed", "allow", "required", "require", "minimum", "maximum", "happen", "happens",
)}

MIN_COVERAGE = 0.55     # idf-weighted share of topical question terms found together in ONE passage
MAX_UNSEEN_SHARE = 0.50  # topical terms that appear nowhere in the corpus (e.g. "hostel") veto the answer ...
MIN_SEMANTIC = 0.50      # ... unless embedding similarity is very high on its own

SYSTEM_PROMPT = (
    "You answer student questions about university academic regulations and syllabi. "
    "Use ONLY the numbered context passages provided. Never use outside knowledge and never guess. "
    "Cite every statement with the passage number in square brackets, like [1] or [2][3]. "
    "Only cite numbers that exist in the context. Be concise and precise with numbers, dates and conditions. "
    f"If the context does not contain the answer, reply with exactly: {INSUFFICIENT_MARKER}"
)


def assess_support(question: str, results: list[dict], retriever=None) -> dict:
    """Decide whether the retrieved passages plausibly contain the answer, and score confidence.

    A question is answered only if (a) embedding similarity is very high, or (b) the question's topical
    terms co-occur in a single retrieved passage AND no important term is missing from the whole corpus.
    """
    if not results:
        return {"supported": False, "confidence": 0, "label": "None", "coverage": 0.0, "top_semantic": 0.0}
    terms = {t for t in tokenize(question) if t not in GENERIC_TERMS}
    idf = retriever.idf if retriever else (lambda t: 1.0)
    weight = {t: idf(t) for t in terms}
    if retriever:  # a word found nowhere in the corpus counts no more than the rarest word that is found
        seen = [w for t, w in weight.items() if retriever.knows(t)]
        cap = max(seen) if seen else 1.0
        weight = {t: (w if retriever.knows(t) else min(w, cap)) for t, w in weight.items()}
    total = sum(weight.values())
    coverage, unseen_share = 0.0, 0.0
    if terms and total > 0:
        for r in results[:3]:
            toks = set(tokenize(r["text"] + " " + r["document_name"].replace("_", " ")))
            coverage = max(coverage, sum(w for t, w in weight.items() if t in toks) / total)
        if retriever:
            unseen_share = sum(w for t, w in weight.items() if not retriever.knows(t)) / total
    top_sem = max(0.0, max(r["semantic_score"] for r in results))
    supported = top_sem >= MIN_SEMANTIC or (coverage >= MIN_COVERAGE and unseen_share < MAX_UNSEEN_SHARE)
    score = round(100 * (0.5 * min(1.0, top_sem / 0.65) + 0.5 * coverage))
    if not supported:
        score = min(score, 30)
    label = "High" if score >= 70 else "Medium" if score >= 45 else "Low"
    return {"supported": supported, "confidence": score, "label": label,
            "coverage": round(coverage, 3), "top_semantic": round(top_sem, 3)}


# ----------------------------------------------------------------------------- LLM
def resolve_provider() -> str:
    provider = (os.getenv("LLM_PROVIDER") or "").strip().lower()
    if provider in ("anthropic", "openai"):
        return provider if os.getenv(f"{provider.upper()}_API_KEY") else "none"
    if provider == "none":
        return "none"
    if os.getenv("ANTHROPIC_API_KEY"):
        return "anthropic"
    if os.getenv("OPENAI_API_KEY"):
        return "openai"
    return "none"


def _post_json(url: str, headers: dict, payload: dict, timeout: int = 45) -> dict:
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode())


def build_context(results: list[dict]) -> str:
    return "\n\n".join(
        f"[{i}] Document: {r['document_name']} | Page: {r['page']}\n{r['text']}" for i, r in enumerate(results, 1)
    )


def call_llm(question: str, results: list[dict]) -> str:
    provider = resolve_provider()
    user_msg = f"Context passages:\n\n{build_context(results)}\n\nQuestion: {question}"
    model = os.getenv("LLM_MODEL") or ""
    if provider == "anthropic":
        data = _post_json(
            "https://api.anthropic.com/v1/messages",
            {"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01",
             "content-type": "application/json"},
            {"model": model or "claude-sonnet-5-5", "max_tokens": 700, "temperature": 0,
             "system": SYSTEM_PROMPT, "messages": [{"role": "user", "content": user_msg}]},
        )
        return "".join(b.get("text", "") for b in data.get("content", [])).strip()
    if provider == "openai":
        base = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        data = _post_json(
            f"{base}/chat/completions",
            {"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}", "content-type": "application/json"},
            {"model": model or "gpt-4o-mini", "temperature": 0,
             "messages": [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user_msg}]},
        )
        return data["choices"][0]["message"]["content"].strip()
    raise RuntimeError("No LLM provider configured")


# ----------------------------------------------------------------------------- extractive fallback
def _sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n", text)
    return [p.strip() for p in parts if len(p.split()) >= 7]  # drops headings and fragments


def extractive_answer(question: str, results: list[dict], max_sentences: int = 4) -> tuple[str, set[int]]:
    """Pick the most relevant sentences verbatim from retrieved passages. Nothing is generated."""
    q_terms = {t for t in tokenize(question) if t not in GENERIC_TERMS} or set(tokenize(question))
    scored = []
    for rank, r in enumerate(results[:3], start=1):
        for pos, sent in enumerate(_sentences(r["text"])):
            overlap = len(q_terms & set(tokenize(sent)))
            if overlap:
                scored.append((overlap + 0.5 * r["hybrid_score"] - 0.01 * pos, rank, pos, sent))
    scored.sort(key=lambda s: s[0], reverse=True)
    if scored:  # keep only sentences nearly as relevant as the best one
        scored = [s for s in scored if s[0] >= 0.75 * scored[0][0]]
    picked = sorted(scored[:max_sentences], key=lambda s: (s[1], s[2]))
    if not picked:
        picked = [(0, 1, 0, s) for s in _sentences(results[0]["text"])[:2]]
    lines = [f"- {sent} [{rank}]" for _, rank, _, sent in picked]
    used = {rank for _, rank, _, _ in picked}
    return "Based on the retrieved passages:\n" + "\n".join(lines), used


# ----------------------------------------------------------------------------- public API
def generate_answer(question: str, results: list[dict], use_llm: bool = True, retriever=None) -> dict:
    """Return {'answer', 'mode', 'supported', 'cited', 'confidence', ...}. Citations only reference retrieved chunks."""
    if not results:
        return {"answer": REFUSAL_MESSAGE, "mode": "refusal", "supported": False,
                "cited": set(), "assessment": assess_support(question, results), "llm_error": None}
    assessment = assess_support(question, results, retriever)
    if not assessment["supported"]:
        return {"answer": REFUSAL_MESSAGE, "mode": "refusal", "supported": False, "cited": set(),
                "assessment": assessment, "llm_error": None}

    llm_error = None
    if use_llm and resolve_provider() != "none":
        try:
            text = call_llm(question, results)
            if INSUFFICIENT_MARKER in text:
                return {"answer": REFUSAL_MESSAGE, "mode": "refusal", "supported": False, "cited": set(),
                        "assessment": {**assessment, "supported": False, "confidence": min(assessment["confidence"], 30),
                                       "label": "Low"}, "llm_error": None}
            # keep only citation markers that point at real retrieved passages
            valid = set(range(1, len(results) + 1))
            cited = {int(n) for n in re.findall(r"\[(\d+)\]", text)} & valid
            text = re.sub(r"\[(\d+)\]", lambda m: m.group(0) if int(m.group(1)) in valid else "", text)
            return {"answer": text, "mode": "llm", "supported": True, "cited": cited or {1},
                    "assessment": assessment, "llm_error": None}
        except Exception as exc:  # network error, bad key, quota ...
            log.warning("LLM call failed, using extractive fallback: %s", exc)
            llm_error = str(exc)

    text, used = extractive_answer(question, results)
    return {"answer": text, "mode": "extractive", "supported": True, "cited": used,
            "assessment": assessment, "llm_error": llm_error}
