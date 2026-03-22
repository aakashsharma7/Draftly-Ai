"""LlamaIndex chat engine with Qdrant backend + LangChain memory for multi-turn."""

from __future__ import annotations

from typing import AsyncGenerator

from llama_index.core import Settings as LlamaSettings
from llama_index.core.chat_engine import CondensePlusContextChatEngine
from llama_index.core.memory import ChatMemoryBuffer
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.llms.openai import OpenAI as LlamaOpenAI
from llama_index.vector_stores.qdrant import QdrantVectorStore
from llama_index.core import VectorStoreIndex
from qdrant_client import QdrantClient

from api.config import settings

# In-memory session store (use Redis in production)
_session_engines: dict[str, CondensePlusContextChatEngine] = {}


def _build_index(collection: str) -> VectorStoreIndex:
    """Build a LlamaIndex VectorStoreIndex over a Qdrant collection."""
    client = QdrantClient(host=settings.qdrant_host, port=settings.qdrant_port)
    vector_store = QdrantVectorStore(
        client=client,
        collection_name=collection,
        dense_config={"text": settings.openai_embedding_model},
    )
    return VectorStoreIndex.from_vector_store(vector_store=vector_store)


async def build_chat_engine(
    user_id: str,
    session_id: str,
    repo_context: str | None = None,
    collection: str | None = None,
) -> CondensePlusContextChatEngine:
    """
    Build or retrieve a cached CondensePlusContextChatEngine.

    The engine:
    - Uses LlamaIndex for RAG retrieval over Qdrant
    - Maintains multi-turn memory via ChatMemoryBuffer
    - Injects optional code review context for grounded responses
    """
    cache_key = f"{user_id}:{session_id}"
    if cache_key in _session_engines:
        return _session_engines[cache_key]

    # Configure LlamaIndex global settings
    LlamaSettings.llm = LlamaOpenAI(
        model=settings.openai_chat_model,
        api_key=settings.openai_api_key,
        temperature=0.2,
        streaming=True,
    )
    LlamaSettings.embed_model = OpenAIEmbedding(
        model=settings.openai_embedding_model,
        api_key=settings.openai_api_key,
    )

    index = _build_index(collection or settings.qdrant_collection_docs)
    retriever = index.as_retriever(similarity_top_k=6)

    system_prompt = """You are Draftly AI, an expert technical assistant for software development teams.
You have access to your team's architecture documents, design specs, and meeting recordings.
Use ONLY the retrieved context to answer questions — if context is insufficient, say so clearly.
When discussing code, be specific and cite the relevant documentation.
"""

    if repo_context:
        system_prompt += f"\nCurrent code review context: repository '{repo_context}'. Cross-reference architecture docs when discussing this codebase."

    memory = ChatMemoryBuffer.from_defaults(token_limit=4096)

    engine = CondensePlusContextChatEngine.from_defaults(
        retriever=retriever,
        memory=memory,
        system_prompt=system_prompt,
        verbose=False,
    )

    _session_engines[cache_key] = engine
    return engine


def clear_session(user_id: str, session_id: str) -> None:
    """Remove a cached chat session."""
    key = f"{user_id}:{session_id}"
    _session_engines.pop(key, None)
