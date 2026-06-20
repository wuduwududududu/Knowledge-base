from __future__ import annotations

import json
from pathlib import Path

import faiss
import numpy as np

from app.models import DocumentChunk, SearchResult


class VectorStore:
    def __init__(self, storage_dir: Path):
        self.storage_dir = storage_dir
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.index_path = self.storage_dir / "index.faiss"
        self.meta_path = self.storage_dir / "metadata.json"
        self.dimension: int | None = None
        self.index = None
        self.metadata: list[dict] = []
        self._load()

    def _load(self) -> None:
        if self.index_path.exists():
            self.index = faiss.read_index(str(self.index_path))
            self.dimension = self.index.d
        if self.meta_path.exists():
            self.metadata = json.loads(self.meta_path.read_text(encoding="utf-8"))

    def _persist(self) -> None:
        if self.index is not None:
            faiss.write_index(self.index, str(self.index_path))
        self.meta_path.write_text(
            json.dumps(self.metadata, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def add(self, chunks: list[DocumentChunk], embeddings: list[list[float]]) -> None:
        if not chunks:
            return

        matrix = np.array(embeddings, dtype="float32")
        faiss.normalize_L2(matrix)

        if self.index is None:
            self.dimension = matrix.shape[1]
            self.index = faiss.IndexFlatIP(self.dimension)

        self.index.add(matrix)
        for chunk in chunks:
            self.metadata.append(
                {
                    "document_id": chunk.document_id,
                    "document_name": chunk.document_name,
                    "category": chunk.category,
                    "chunk_index": chunk.chunk_index,
                    "content": chunk.content,
                }
            )
        self._persist()

    def search(
        self,
        query_embedding: list[float],
        top_k: int,
        category: str | None = None,
    ) -> list[SearchResult]:
        if self.index is None or not self.metadata:
            return []

        query = np.array([query_embedding], dtype="float32")
        faiss.normalize_L2(query)
        scores, indices = self.index.search(query, min(top_k * 3, len(self.metadata)))

        results: list[SearchResult] = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0:
                continue
            item = self.metadata[idx]
            if category and item["category"] != category:
                continue
            results.append(
                SearchResult(
                    document_id=item["document_id"],
                    document_name=item["document_name"],
                    category=item["category"],
                    chunk_index=item["chunk_index"],
                    content=item["content"],
                    score=float(score),
                )
            )
            if len(results) >= top_k:
                break
        return results
