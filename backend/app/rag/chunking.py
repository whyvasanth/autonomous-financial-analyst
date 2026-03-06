from __future__ import annotations

from app.schemas.common import RAGDocument


def chunk_document(doc: RAGDocument, chunk_size: int = 220, chunk_overlap: int = 40) -> list[RAGDocument]:
    words = doc.text.split()
    if not words:
        return []

    step = max(1, chunk_size - chunk_overlap)
    chunks: list[RAGDocument] = []

    for idx, start in enumerate(range(0, len(words), step)):
        slice_words = words[start : start + chunk_size]
        if not slice_words:
            continue
        chunk_text = " ".join(slice_words)
        chunks.append(
            RAGDocument(
                id=f"{doc.id}-chunk-{idx}",
                text=chunk_text,
                source_type=doc.source_type,
                source_title=doc.source_title,
                source_url=doc.source_url,
                section=doc.section,
                date=doc.date,
            )
        )

    return chunks


def chunk_documents(documents: list[RAGDocument], chunk_size: int = 220, chunk_overlap: int = 40) -> list[RAGDocument]:
    chunked: list[RAGDocument] = []
    for doc in documents:
        chunked.extend(chunk_document(doc, chunk_size=chunk_size, chunk_overlap=chunk_overlap))
    return chunked
