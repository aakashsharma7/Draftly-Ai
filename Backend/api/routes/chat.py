"""Unified streaming chat endpoint (SSE) — RAG + LLM + conversation memory."""

import asyncio
import json
from typing import AsyncGenerator

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import StreamingResponse

from api.dependencies import CurrentUser, DBSession

router = APIRouter(prefix="/chat", tags=["chat"])


async def _stream_sse(generator: AsyncGenerator[str, None]) -> AsyncGenerator[bytes, None]:
    """Format a string generator into SSE byte chunks."""
    async for token in generator:
        data = json.dumps({"token": token})
        yield f"data: {data}\n\n".encode("utf-8")
    yield b"data: [DONE]\n\n"


@router.get("")
async def chat_stream(
    request: Request,
    current_user: CurrentUser,
    db: DBSession,
    query: str = Query(..., min_length=1, max_length=2000),
    repo_context: str | None = Query(None, description="Optional repo name to scope code review context"),
    session_id: str | None = Query(None, description="Conversation session ID for memory"),
) -> StreamingResponse:
    """
    Unified SSE streaming chat endpoint.

    Combines:
    - LlamaIndex hybrid RAG retrieval over ingested documents
    - Optional code review context from the specified repo
    - LangChain ConversationBufferMemory for multi-turn
    """
    from rag_engine.chat_engine import build_chat_engine

    async def token_generator() -> AsyncGenerator[str, None]:
        try:
            engine = await build_chat_engine(
                user_id=str(current_user.id),
                session_id=session_id or str(current_user.id),
                repo_context=repo_context,
            )
            async for token in engine.astream_chat(query):
                # Check if client disconnected
                if await request.is_disconnected():
                    break
                yield token
        except Exception as e:
            yield f"\n\n[ERROR] {str(e)}"

    return StreamingResponse(
        _stream_sse(token_generator()),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )
