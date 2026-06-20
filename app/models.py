from __future__ import annotations

from dataclasses import dataclass


@dataclass
class DocumentChunk:
    document_id: int
    document_name: str
    category: str
    chunk_index: int
    content: str


@dataclass
class SearchResult:
    document_id: int
    document_name: str
    category: str
    chunk_index: int
    content: str
    score: float
