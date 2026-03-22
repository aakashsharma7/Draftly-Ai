"""Async GitHub REST API client — fetch diffs, post inline review comments."""

from __future__ import annotations

from dataclasses import dataclass

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from api.config import settings


BASE_URL = "https://api.github.com"
HEADERS = {
    "Authorization": f"Bearer {settings.github_token}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}

# Retry configuration for transient failures (rate limits, network errors)
_retry_on_http_error = retry_if_exception_type(httpx.HTTPStatusError) | retry_if_exception_type(httpx.ConnectError)


@dataclass
class PullRequestInfo:
    number: int
    title: str
    head_sha: str
    base_sha: str
    diff_url: str
    html_url: str


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=_retry_on_http_error,
    reraise=True,
)
async def get_pull_request(repo: str, pr_number: int) -> PullRequestInfo:
    """Fetch PR metadata with retry on transient errors."""
    url = f"{BASE_URL}/repos/{repo}/pulls/{pr_number}"
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(url, headers=HEADERS)
        resp.raise_for_status()
        data = resp.json()
        return PullRequestInfo(
            number=data["number"],
            title=data["title"],
            head_sha=data["head"]["sha"],
            base_sha=data["base"]["sha"],
            diff_url=data["diff_url"],
            html_url=data["html_url"],
        )


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=_retry_on_http_error,
    reraise=True,
)
async def get_pr_diff(repo: str, pr_number: int) -> str:
    """Fetch the unified diff of a PR with retry on transient errors."""
    url = f"{BASE_URL}/repos/{repo}/pulls/{pr_number}"
    headers = {**HEADERS, "Accept": "application/vnd.github.v3.diff"}
    async with httpx.AsyncClient(timeout=60, follow_redirects=True) as client:
        resp = await client.get(url, headers=headers)
        resp.raise_for_status()
        return resp.text


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=_retry_on_http_error,
    reraise=True,
)
async def post_review(
    repo: str,
    pr_number: int,
    commit_sha: str,
    body: str,
    inline_comments: list[dict],
    event: str = "COMMENT",
) -> dict:
    """
    Post a full review with inline comments to a GitHub PR.

    Args:
        repo: full repo name (owner/repo)
        pr_number: PR number
        commit_sha: HEAD commit SHA
        body: overall review summary
        inline_comments: list of {"path": str, "line": int, "body": str}
        event: APPROVE | REQUEST_CHANGES | COMMENT
    """
    url = f"{BASE_URL}/repos/{repo}/pulls/{pr_number}/reviews"
    payload = {
        "commit_id": commit_sha,
        "body": body,
        "event": event,
        "comments": [
            {
                "path": c["path"],
                "line": c["line"],
                "body": c["body"],
                "side": "RIGHT",
            }
            for c in inline_comments
        ],
    }
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(url, json=payload, headers=HEADERS)
        resp.raise_for_status()
        return resp.json()


async def post_pr_comment(repo: str, pr_number: int, body: str) -> dict:
    """Post a top-level PR comment (not inline)."""
    url = f"{BASE_URL}/repos/{repo}/issues/{pr_number}/comments"
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(url, json={"body": body}, headers=HEADERS)
        resp.raise_for_status()
        return resp.json()


def build_review_body(result) -> str:
    """Format a ReviewResult into a GitHub review summary markdown."""
    score_emoji = "🟢" if result.score >= 7 else ("🟡" if result.score >= 5 else "🔴")
    approved_str = "✅ **Approved**" if result.approved else "❌ **Changes Requested**"
    
    lines = [
        f"## Draftly AI Code Review {score_emoji}",
        f"**Score:** {result.score}/10 &nbsp;|&nbsp; {approved_str}",
        "",
        f"### Summary",
        result.summary,
    ]

    if result.security_flags:
        lines += ["", "### 🔒 Security Flags"]
        for flag in result.security_flags:
            lines.append(f"- {flag}")

    if result.suggestions:
        lines += ["", "### 💡 Suggestions"]
        for s in result.suggestions:
            lines.append(f"- {s}")

    lines += ["", "---", "*Powered by [Draftly AI](https://github.com/draftly-ai)*"]
    return "\n".join(lines)
