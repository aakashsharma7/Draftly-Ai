"""Parse git unified diff format into structured FileDiff objects."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Sequence

from unidiff import PatchSet


@dataclass
class Hunk:
    source_start: int
    source_length: int
    target_start: int
    target_length: int
    added_lines: list[str] = field(default_factory=list)
    removed_lines: list[str] = field(default_factory=list)
    context_lines: list[str] = field(default_factory=list)


@dataclass
class FileDiff:
    filename: str
    old_filename: str
    is_new_file: bool
    is_deleted_file: bool
    is_renamed: bool
    hunks: list[Hunk] = field(default_factory=list)

    @property
    def added_lines(self) -> list[str]:
        lines = []
        for h in self.hunks:
            lines.extend(h.added_lines)
        return lines

    @property
    def removed_lines(self) -> list[str]:
        lines = []
        for h in self.hunks:
            lines.extend(h.removed_lines)
        return lines

    @property
    def added_code(self) -> str:
        return "\n".join(self.added_lines)

    def to_context_block(self) -> str:
        """Return a formatted diff block suitable for LLM context."""
        lines = [f"### File: {self.filename}"]
        for hunk in self.hunks:
            lines.append(f"@@ -{hunk.source_start},{hunk.source_length} +{hunk.target_start},{hunk.target_length} @@")
            for line in hunk.removed_lines:
                lines.append(f"- {line}")
            for line in hunk.added_lines:
                lines.append(f"+ {line}")
        return "\n".join(lines)


def parse_diff(raw_diff: str) -> list[FileDiff]:
    """Parse a unified git diff string into a list of FileDiff objects."""
    patch = PatchSet(raw_diff)
    file_diffs: list[FileDiff] = []

    for patched_file in patch:
        hunks: list[Hunk] = []
        for hunk in patched_file:
            h = Hunk(
                source_start=hunk.source_start,
                source_length=hunk.source_length,
                target_start=hunk.target_start,
                target_length=hunk.target_length,
                added_lines=[str(line.value).rstrip("\n") for line in hunk if line.is_added],
                removed_lines=[str(line.value).rstrip("\n") for line in hunk if line.is_removed],
                context_lines=[str(line.value).rstrip("\n") for line in hunk if line.is_context],
            )
            hunks.append(h)

        file_diffs.append(
            FileDiff(
                filename=patched_file.path,
                old_filename=patched_file.source_file,
                is_new_file=patched_file.is_added_file,
                is_deleted_file=patched_file.is_removed_file,
                is_renamed=patched_file.is_rename,
                hunks=hunks,
            )
        )

    return file_diffs


def get_changed_filenames(raw_diff: str) -> list[str]:
    """Quick extraction — just the filenames changed."""
    return [fd.filename for fd in parse_diff(raw_diff)]
