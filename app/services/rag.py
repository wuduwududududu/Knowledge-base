from __future__ import annotations

from pathlib import Path

from app.config import Settings
from app.models import DocumentChunk
from app.schemas import AskResponse, SourceItem, UploadResponse
from app.services.classifier import classify_document, classify_question
from app.services.database import Database
from app.services.documents import clean_text, chunk_text, extract_text
from app.services.llm import ChatClient, EmbeddingClient
from app.services.vector_store import VectorStore


class RAGService:
    def __init__(
        self,
        settings: Settings,
        database: Database,
        vector_store: VectorStore,
        embedding_client: EmbeddingClient,
        chat_client: ChatClient,
    ):
        self.settings = settings
        self.database = database
        self.vector_store = vector_store
        self.embedding_client = embedding_client
        self.chat_client = chat_client
        self.settings.upload_path.mkdir(parents=True, exist_ok=True)

    def ingest_document(self, filename: str, file_bytes: bytes) -> UploadResponse:
        safe_name = Path(filename).name
        if not safe_name:
            raise ValueError("文件名不能为空")

        destination = self.settings.upload_path / safe_name
        destination.write_bytes(file_bytes)

        raw_text = extract_text(destination)
        text = clean_text(raw_text)
        if not text:
            raise ValueError("文档内容为空或无法解析")

        category = classify_document(text, safe_name)
        chunks = chunk_text(
            text=text,
            chunk_size=self.settings.chunk_size,
            overlap=self.settings.chunk_overlap,
        )
        if not chunks:
            raise ValueError("文档切片失败")

        document_id = self.database.create_document(
            filename=safe_name,
            storage_path=str(destination),
            category=category,
            chunk_count=len(chunks),
        )

        records = [
            DocumentChunk(
                document_id=document_id,
                document_name=safe_name,
                category=category,
                chunk_index=index,
                content=chunk,
            )
            for index, chunk in enumerate(chunks)
        ]
        embeddings = self.embedding_client.embed([record.content for record in records])
        self.vector_store.add(records, embeddings)

        return UploadResponse(
            success=True,
            document_id=document_id,
            filename=safe_name,
            chunk_count=len(records),
            category=category,
        )

    def list_documents(self) -> list[dict]:
        return [dict(row) for row in self.database.list_documents()]

    def ask(self, question: str) -> AskResponse:
        category = classify_question(question)
        query_embedding = self.embedding_client.embed([question])[0]

        results = self.vector_store.search(
            query_embedding=query_embedding,
            top_k=self.settings.top_k,
            category=category if category != "通用类" else None,
        )
        if not results and category != "通用类":
            results = self.vector_store.search(
                query_embedding=query_embedding,
                top_k=self.settings.top_k,
                category=None,
            )

        filtered = [item for item in results if item.score >= self.settings.min_similarity]
        if not filtered:
            answer = "知识库中未找到足够依据"
            response = AskResponse(answer=answer, category=category, sources=[], fallback=True)
            self.database.log_chat(question, answer, category, True)
            return response

        answer = self.chat_client.answer(question, [item.content for item in filtered])
        fallback = "知识库中未找到足够依据" in answer
        response = AskResponse(
            answer=answer,
            category=category,
            fallback=fallback,
            sources=[
                SourceItem(
                    document_id=item.document_id,
                    document_name=item.document_name,
                    category=item.category,
                    chunk_index=item.chunk_index,
                    content=item.content,
                    score=round(item.score, 4),
                )
                for item in filtered
            ],
        )
        self.database.log_chat(question, answer, category, fallback)
        return response
