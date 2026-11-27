"""Embeddings, FAISS semantic search, BM25 keyword search and hybrid fusion."""
from __future__ import annotations

import logging
import math
import os
import re
import zlib
from collections import Counter

import numpy as np

try:
    import faiss  # type: ignore
except ImportError:  # pragma: no cover
    faiss = None

from document_processor import file_stem_title

log = logging.getLogger("lpu.retrieval")

STOPWORDS = {
    "a", "an", "the", "and", "or", "of", "to", "in", "on", "for", "is", "are", "was", "were", "be", "been",
    "do", "does", "did", "can", "could", "should", "would", "will", "shall", "may", "might", "must", "what",
    "which", "who", "whom", "when", "where", "why", "how", "i", "me", "my", "we", "our", "you", "your", "it",
    "its", "this", "that", "these", "those", "at", "by", "with", "from", "as", "if", "then", "than", "there",
    "any", "about", "into", "per", "get", "have", "has", "had", "need", "tell", "me",
}


# Everyday words students use for terms the documents spell out in full.
ALIASES = {"exam": "examination", "exams": "examination", "examinations": "examination", "gpa": "cgpa",
           "lecture": "class", "lectures": "class", "marks": "mark", "absent": "absence", "absences": "absence"}


def _stem(token: str) -> str:
    token = ALIASES.get(token, token)
    if len(token) > 3 and token.endswith("s") and not token.endswith("ss"):
        token = token[:-1]
    if len(token) > 5:
        for suffix in ("ing", "ed"):
            if token.endswith(suffix):
                return token[: -len(suffix)]
    return token


def tokenize(text: str, remove_stopwords: bool = True) -> list[str]:
    out = []
    for raw in re.findall(r"[a-z0-9]+(?:\+)?", text.lower()):
        stem = _stem(raw)
        if remove_stopwords and (raw in STOPWORDS or stem in STOPWORDS):
            continue
        out.append(stem)
    return out


# ----------------------------------------------------------------------------- embeddings
class HashingEmbedder:
    """Deterministic offline fallback (hashed bag of words + bigrams). Not semantic; used for tests/offline."""

    name = "hashing-fallback"

    def __init__(self, dim: int = 384):
        self.dim = dim

    def encode(self, texts: list[str], batch_size: int = 32) -> np.ndarray:
        out = np.zeros((len(texts), self.dim), dtype="float32")
        for i, text in enumerate(texts):
            toks = tokenize(text)
            feats = toks + [f"{a}_{b}" for a, b in zip(toks, toks[1:])]
            for f in feats:
                h = zlib.crc32(f.encode())
                out[i, h % self.dim] += 1.0
        norms = np.linalg.norm(out, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        return out / norms


class Embedder:
    """Sentence-Transformers embeddings with L2 normalisation (cosine == inner product)."""

    def __init__(self, backend: str | None = None, model_name: str | None = None):
        backend = (backend or os.getenv("EMBEDDING_BACKEND") or "sentence-transformers").lower()
        self.model_name = model_name or os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
        self._model = None
        self._fallback = None
        if backend == "hashing":
            self._fallback = HashingEmbedder()
            self.name = self._fallback.name
            return
        try:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(self.model_name)
            self.name = self.model_name
        except Exception as exc:  # model download failed / offline
            log.warning("Could not load %s (%s). Falling back to the hashing embedder.", self.model_name, exc)
            self._fallback = HashingEmbedder()
            self.name = self._fallback.name

    @property
    def dim(self) -> int:
        return self._fallback.dim if self._fallback else self._model.get_sentence_embedding_dimension()

    def encode(self, texts: list[str], batch_size: int = 32) -> np.ndarray:
        if not texts:
            return np.zeros((0, self.dim), dtype="float32")
        if self._fallback:
            return self._fallback.encode(texts)
        vecs = self._model.encode(texts, batch_size=batch_size, normalize_embeddings=True,
                                  convert_to_numpy=True, show_progress_bar=False)
        return np.asarray(vecs, dtype="float32")


# ----------------------------------------------------------------------------- BM25
class BM25:
    """Okapi BM25 implemented directly (no extra dependency)."""

    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.doc_tokens: list[list[str]] = []
        self.df: Counter = Counter()
        self.avgdl = 0.0

    def fit(self, docs_tokens: list[list[str]]) -> "BM25":
        self.doc_tokens = docs_tokens
        self.df = Counter(t for d in docs_tokens for t in set(d))
        self.avgdl = (sum(len(d) for d in docs_tokens) / len(docs_tokens)) if docs_tokens else 0.0
        self._tf = [Counter(d) for d in docs_tokens]
        return self

    def scores(self, query_tokens: list[str]) -> np.ndarray:
        n = len(self.doc_tokens)
        out = np.zeros(n, dtype="float32")
        if not n:
            return out
        for term in set(query_tokens):
            df = self.df.get(term, 0)
            if not df:
                continue
            idf = math.log(1 + (n - df + 0.5) / (df + 0.5))
            for i, tf in enumerate(self._tf):
                f = tf.get(term, 0)
                if f:
                    dl = len(self.doc_tokens[i])
                    out[i] += idf * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * dl / (self.avgdl or 1)))
        return out


# ----------------------------------------------------------------------------- hybrid retriever
class HybridRetriever:
    """Combines FAISS cosine similarity with BM25 using a weighted sum of normalised scores."""

    def __init__(self, embedder=None, alpha: float = 0.6):
        self.embedder = embedder or Embedder()
        self.alpha = alpha  # weight of the semantic score
        self.chunks: list[dict] = []
        self.embeddings = np.zeros((0, 1), dtype="float32")
        self.index = None
        self.bm25 = BM25()

    @staticmethod
    def _index_text(chunk: dict) -> str:
        return f"{file_stem_title(chunk['document_name'])}. {chunk['text']}"

    def build(self, chunks: list[dict]) -> None:
        self.chunks = list(chunks)
        texts = [self._index_text(c) for c in self.chunks]
        self.bm25 = BM25().fit([tokenize(t) for t in texts])
        if not self.chunks:
            self.embeddings, self.index = np.zeros((0, 1), dtype="float32"), None
            return
        self.embeddings = self.embedder.encode(texts)
        if faiss is not None:
            self.index = faiss.IndexFlatIP(self.embeddings.shape[1])
            self.index.add(self.embeddings)
        else:  # pragma: no cover
            self.index = None

    def idf(self, token: str) -> float:
        """BM25 idf of a (stemmed) token; tokens absent from the corpus get the maximum value."""
        n = len(self.chunks)
        df = self.bm25.df.get(token, 0)
        return math.log(1 + (n - df + 0.5) / (df + 0.5))

    def knows(self, token: str) -> bool:
        return self.bm25.df.get(token, 0) > 0

    def semantic_search(self, query: str, k: int = 10) -> list[tuple[int, float]]:
        if not self.chunks:
            return []
        k = min(k, len(self.chunks))
        q = self.embedder.encode([query])
        if self.index is not None:
            scores, ids = self.index.search(q, k)
            return [(int(i), float(s)) for i, s in zip(ids[0], scores[0]) if i >= 0]
        sims = (self.embeddings @ q[0])  # pragma: no cover
        order = np.argsort(-sims)[:k]
        return [(int(i), float(sims[i])) for i in order]

    def bm25_search(self, query: str, k: int = 10) -> list[tuple[int, float]]:
        scores = self.bm25.scores(tokenize(query))
        order = np.argsort(-scores)[:k]
        return [(int(i), float(scores[i])) for i in order if scores[i] > 0]

    def search(self, query: str, top_k: int = 5, candidate_k: int = 20) -> list[dict]:
        if not self.chunks:
            return []
        sem = dict(self.semantic_search(query, candidate_k))
        kw = dict(self.bm25_search(query, candidate_k))
        candidates = set(sem) | set(kw)
        if not candidates:
            return []
        q = self.embedder.encode([query])[0]
        all_bm25 = self.bm25.scores(tokenize(query))
        max_bm25 = float(all_bm25.max()) if all_bm25.size else 0.0
        results = []
        for i in candidates:
            sem_score = float(self.embeddings[i] @ q)
            bm_raw = float(all_bm25[i])
            bm_norm = bm_raw / max_bm25 if max_bm25 > 0 else 0.0
            hybrid = self.alpha * max(sem_score, 0.0) + (1 - self.alpha) * bm_norm
            results.append({
                **self.chunks[i],
                "semantic_score": round(sem_score, 4),
                "bm25_score": round(bm_raw, 4),
                "bm25_norm": round(bm_norm, 4),
                "hybrid_score": round(hybrid, 4),
            })
        results.sort(key=lambda r: r["hybrid_score"], reverse=True)
        for rank, r in enumerate(results[:top_k], start=1):
            r["rank"] = rank
        return results[:top_k]
