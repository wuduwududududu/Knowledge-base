from __future__ import annotations

import hashlib
import math
from typing import Protocol

import numpy as np
from openai import OpenAI

from app.config import Settings


class EmbeddingClient(Protocol):
    def embed(self, texts: list[str]) -> list[list[float]]:
        ...


class ChatClient(Protocol):
    def answer(self, question: str, contexts: list[str]) -> str:
        ...


class OpenAIEmbeddingClient:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.client = OpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
        )

    def embed(self, texts: list[str]) -> list[list[float]]:
        response = self.client.embeddings.create(
            model=self.settings.embedding_model,
            input=texts,
        )
        return [item.embedding for item in response.data]


class LocalHashEmbeddingClient:
    def __init__(self, dimension: int = 256):
        self.dimension = dimension

    def embed(self, texts: list[str]) -> list[list[float]]:
        return [self._embed_one(text) for text in texts]

    def _embed_one(self, text: str) -> list[float]:
        vector = np.zeros(self.dimension, dtype="float32")
        tokens = self._tokenize(text)
        if not tokens:
            return vector.tolist()

        for token in tokens:
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            index = int.from_bytes(digest[:4], "big") % self.dimension
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            weight = 1.0 + min(len(token), 12) / 12.0
            vector[index] += sign * weight

        norm = math.sqrt(float(np.dot(vector, vector)))
        if norm > 0:
            vector /= norm
        return vector.tolist()

    def _tokenize(self, text: str) -> list[str]:
        compact = "".join(ch if ch.isalnum() else " " for ch in text.lower())
        words = [word for word in compact.split() if word]
        chars = [char for char in text if not char.isspace() and char.isalnum()]
        bigrams = ["".join(chars[index:index + 2]) for index in range(len(chars) - 1)]
        trigrams = ["".join(chars[index:index + 3]) for index in range(len(chars) - 2)]
        tokens = words + chars + bigrams + trigrams
        return tokens or ["empty"]


class OpenAIChatClient:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.client = OpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
        )

    def answer(self, question: str, contexts: list[str]) -> str:
        context_block = "\n\n".join(
            f"[片段 {idx + 1}]\n{context}" for idx, context in enumerate(contexts)
        )
        prompt = (
            "你是企业知识库助手。请严格根据给定资料回答问题。"
            "如果资料不足，请明确回答“知识库中未找到足够依据”，不要编造。\n\n"
            f"资料：\n{context_block}\n\n"
            f"问题：{question}"
        )
        response = self.client.chat.completions.create(
            model=self.settings.chat_model,
            messages=[
                {"role": "system", "content": "你负责基于知识库进行中文问答。"},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )
        return response.choices[0].message.content or "知识库中未找到足够依据"


def build_embedding_client(settings: Settings) -> EmbeddingClient:
    if settings.embedding_model.lower() == "local-hash":
        return LocalHashEmbeddingClient()
    return OpenAIEmbeddingClient(settings)
