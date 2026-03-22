"""LLM reviewer — LangChain chain: code diff + AST + security context → GPT-4o → structured review."""

from __future__ import annotations

import json
from dataclasses import dataclass, field

from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from api.config import settings
from review_engine.prompts.review_prompt import REVIEW_SYSTEM_PROMPT, REVIEW_HUMAN_PROMPT

# Retry configuration for LLM API transient errors
_retry_on_llm_error = retry_if_exception_type(Exception)


# ── Schema for structured LLM output ─────────────────────────────────────────

class InlineComment(BaseModel):
    filename: str
    line: int
    body: str
    severity: str = Field(default="info", pattern="^(info|warning|critical)$")
    category: str = Field(default="general")


class ReviewResult(BaseModel):
    summary: str = Field(description="Overall PR review summary (2-4 sentences)")
    score: int = Field(ge=1, le=10, description="Code quality score 1-10")
    inline_comments: list[InlineComment] = Field(default_factory=list)
    security_flags: list[str] = Field(default_factory=list, description="High-level security concerns")
    suggestions: list[str] = Field(default_factory=list, description="Top improvement suggestions")
    approved: bool = Field(description="Whether PR can be merged as-is")


# ── LLM Setup ─────────────────────────────────────────────────────────────────

def _get_llm(use_groq: bool = False):
    if use_groq and settings.groq_api_key:
        return ChatGroq(
            api_key=settings.groq_api_key,
            model=settings.groq_model,
            temperature=0.1,
            max_tokens=4096,
        )
    return ChatOpenAI(
        api_key=settings.openai_api_key,
        model=settings.openai_chat_model,
        temperature=0.1,
        max_tokens=4096,
    )


# ── Review Chain ──────────────────────────────────────────────────────────────

def build_review_chain(use_groq: bool = False):
    """Build the LangChain review chain."""
    llm = _get_llm(use_groq)
    parser = JsonOutputParser(pydantic_object=ReviewResult)

    prompt = ChatPromptTemplate.from_messages([
        ("system", REVIEW_SYSTEM_PROMPT),
        ("human", REVIEW_HUMAN_PROMPT),
    ])

    chain = prompt | llm | parser
    return chain


@retry(
    stop=stop_after_attempt(2),
    wait=wait_exponential(multiplier=1, min=1, max=5),
    retry=_retry_on_llm_error,
    reraise=False,
)
async def _invoke_chain(chain, inputs: dict):
    """Invoke chain with retry logic."""
    return await chain.ainvoke(inputs)


async def run_review(
    diff_context: str,
    ast_context: str,
    security_context: str,
    rag_context: str,
    pr_title: str,
    repo_name: str,
) -> ReviewResult:
    """
    Execute the LangChain review chain against the PR diff.

    Args:
        diff_context: Formatted diff from diff_parser
        ast_context: AST summary from ast_parser
        security_context: Bandit scan results
        rag_context: Retrieved docs from Qdrant (architecture, design specs, etc.)
        pr_title: GitHub PR title
        repo_name: Repository full name
    """
    chain = build_review_chain()

    try:
        result_dict = await _invoke_chain(chain, {
            "pr_title": pr_title,
            "repo_name": repo_name,
            "diff_context": diff_context[:8000],      # token guard
            "ast_context": ast_context[:2000],
            "security_context": security_context[:2000],
            "rag_context": rag_context[:3000],
        })
        return ReviewResult(**result_dict)

    except Exception as e:
        # Fallback to Groq
        try:
            chain_groq = build_review_chain(use_groq=True)
            result_dict = await _invoke_chain(chain_groq, {
                "pr_title": pr_title,
                "repo_name": repo_name,
                "diff_context": diff_context[:6000],
                "ast_context": ast_context[:1500],
                "security_context": security_context[:1500],
                "rag_context": rag_context[:2000],
            })
            return ReviewResult(**result_dict)
        except Exception as fallback_err:
            # Final fallback — return a minimal error result
            return ReviewResult(
                summary=f"Review failed: {e}. Fallback also failed: {fallback_err}",
                score=0,
                inline_comments=[],
                security_flags=[],
                suggestions=[],
                approved=False,
            )
