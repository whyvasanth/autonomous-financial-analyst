from __future__ import annotations

from app.config import Settings
from app.rag.chunking import chunk_documents
from app.rag.vector_store import EmbeddingEngine, FaissVectorStore, RetrievalResult
from app.schemas.common import RAGDocument


class RAGAgent:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.embedding_engine = EmbeddingEngine(settings.embedding_model_name)
        self.store = FaissVectorStore(self.embedding_engine)

    def build_index(self, documents: list[RAGDocument]) -> list[RAGDocument]:
        chunked = chunk_documents(
            documents,
            chunk_size=self.settings.chunk_size,
            chunk_overlap=self.settings.chunk_overlap,
        )
        self.store.add_documents(chunked)
        return chunked

    def retrieve(self, query: str, top_k: int = 5) -> list[RetrievalResult]:
        return self.store.retrieve(query=query, top_k=top_k)
