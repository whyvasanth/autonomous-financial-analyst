from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from typing import Sequence

import numpy as np

from app.schemas.common import RAGDocument

try:
    import faiss  # type: ignore
except Exception:  # pragma: no cover - optional dependency fallback
    faiss = None

try:
    from sentence_transformers import SentenceTransformer
except Exception:  # pragma: no cover - optional dependency fallback
    SentenceTransformer = None  # type: ignore


@dataclass
class RetrievalResult:
    document: RAGDocument
    score: float


class EmbeddingEngine:
    def __init__(self, model_name: str) -> None:
        self.dim = 384
        self._model = None
        if SentenceTransformer is not None:
            try:
                self._model = SentenceTransformer(model_name)
                sample = self._model.encode(["warmup"], normalize_embeddings=True)
                self.dim = int(sample.shape[1])
            except Exception:
                self._model = None

    def _hash_embed(self, text: str) -> np.ndarray:
        vector = np.zeros(self.dim, dtype=np.float32)
        tokens = re.findall(r"\w+", text.lower())
        if not tokens:
            return vector

        for token in tokens:
            digest = hashlib.md5(token.encode("utf-8")).hexdigest()
            idx = int(digest, 16) % self.dim
            vector[idx] += 1.0

        norm = np.linalg.norm(vector)
        if norm > 0:
            vector /= norm
        return vector

    def encode(self, texts: Sequence[str]) -> np.ndarray:
        if not texts:
            return np.empty((0, self.dim), dtype=np.float32)

        if self._model is not None:
            embeddings = self._model.encode(list(texts), normalize_embeddings=True)
            return np.asarray(embeddings, dtype=np.float32)

        return np.vstack([self._hash_embed(text) for text in texts]).astype(np.float32)


class FaissVectorStore:
    def __init__(self, embedding_engine: EmbeddingEngine) -> None:
        self.embedding_engine = embedding_engine
        self.documents: list[RAGDocument] = []
        self.embeddings = np.empty((0, self.embedding_engine.dim), dtype=np.float32)
        self.index = None

    def add_documents(self, docs: list[RAGDocument]) -> None:
        if not docs:
            return

        new_embeddings = self.embedding_engine.encode([doc.text for doc in docs])
        if new_embeddings.size == 0:
            return

        start = len(self.documents)
        self.documents.extend(docs)

        if self.embeddings.size == 0:
            self.embeddings = new_embeddings
        else:
            self.embeddings = np.vstack([self.embeddings, new_embeddings])

        if faiss is not None:
            if self.index is None:
                self.index = faiss.IndexFlatIP(new_embeddings.shape[1])
            self.index.add(new_embeddings)

    def retrieve(self, query: str, top_k: int = 5) -> list[RetrievalResult]:
        if not self.documents:
            return []

        query_vec = self.embedding_engine.encode([query])
        if query_vec.size == 0:
            return []

        if faiss is not None and self.index is not None:
            scores, indices = self.index.search(query_vec, min(top_k, len(self.documents)))
            results: list[RetrievalResult] = []
            for score, idx in zip(scores[0], indices[0]):
                if idx < 0:
                    continue
                results.append(RetrievalResult(document=self.documents[int(idx)], score=float(score)))
            return results

        sims = np.dot(self.embeddings, query_vec[0])
        order = np.argsort(-sims)[:top_k]
        return [
            RetrievalResult(document=self.documents[int(i)], score=float(sims[int(i)]))
            for i in order
            if int(i) < len(self.documents)
        ]
