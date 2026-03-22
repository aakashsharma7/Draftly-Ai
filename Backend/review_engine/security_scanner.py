"""Bandit security scanner wrapper — runs bandit on code and parses JSON output."""

from __future__ import annotations

import json
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Literal


@dataclass
class SecurityIssue:
    issue_id: str
    test_name: str
    severity: Literal["LOW", "MEDIUM", "HIGH"]
    confidence: Literal["LOW", "MEDIUM", "HIGH"]
    description: str
    line_number: int
    line_range: list[int]
    code_snippet: str
    filename: str

    def to_dict(self) -> dict:
        return {
            "issue_id": self.issue_id,
            "test_name": self.test_name,
            "severity": self.severity,
            "confidence": self.confidence,
            "description": self.description,
            "line_number": self.line_number,
            "code_snippet": self.code_snippet,
        }


@dataclass
class ScanResult:
    issues: list[SecurityIssue]
    total_lines: int
    error: str | None = None

    @property
    def high_severity_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == "HIGH")

    @property
    def medium_severity_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == "MEDIUM")

    def to_context_block(self) -> str:
        if not self.issues:
            return "Security Scan: No issues found."
        lines = [f"Security Scan: {len(self.issues)} issue(s) found"]
        for issue in self.issues[:15]:  # cap at 15 for LLM context
            lines.append(
                f"  [{issue.severity}/{issue.confidence}] L{issue.line_number}: "
                f"{issue.test_name} — {issue.description}"
            )
        return "\n".join(lines)


def scan_python_code(source_code: str, filename: str = "review.py") -> ScanResult:
    """
    Write source to a temp file, run bandit -f json, parse results.
    Only works for Python — JS requires separate tooling.
    """
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".py", delete=False, encoding="utf-8"
    ) as tmp:
        tmp.write(source_code)
        tmp_path = tmp.name

    try:
        proc = subprocess.run(
            ["bandit", "-f", "json", "-ll", tmp_path],
            capture_output=True,
            text=True,
            timeout=30,
        )
        # bandit exits 1 when issues found — that's ok
        output = proc.stdout
        if not output.strip():
            return ScanResult(issues=[], total_lines=len(source_code.splitlines()))

        data = json.loads(output)
        issues: list[SecurityIssue] = []

        for r in data.get("results", []):
            issues.append(SecurityIssue(
                issue_id=r.get("test_id", ""),
                test_name=r.get("test_name", ""),
                severity=r.get("issue_severity", "LOW").upper(),
                confidence=r.get("issue_confidence", "LOW").upper(),
                description=r.get("issue_text", ""),
                line_number=r.get("line_number", 0),
                line_range=r.get("line_range", []),
                code_snippet=r.get("code", ""),
                filename=filename,
            ))

        metrics = data.get("metrics", {}).get(tmp_path, {})
        total_lines = int(metrics.get("loc", len(source_code.splitlines())))

        return ScanResult(issues=issues, total_lines=total_lines)

    except subprocess.TimeoutExpired:
        return ScanResult(issues=[], total_lines=0, error="Bandit scan timed out")
    except json.JSONDecodeError as e:
        return ScanResult(issues=[], total_lines=0, error=f"JSON parse error: {e}")
    except Exception as e:
        return ScanResult(issues=[], total_lines=0, error=str(e))
    finally:
        Path(tmp_path).unlink(missing_ok=True)


def scan_file_diffs(file_diffs: list) -> dict[str, ScanResult]:
    """Run Bandit on all Python file diffs. Returns filename -> ScanResult map."""
    results: dict[str, ScanResult] = {}
    for fd in file_diffs:
        if fd.filename.endswith(".py") and fd.added_code:
            results[fd.filename] = scan_python_code(fd.added_code, filename=fd.filename)
    return results
