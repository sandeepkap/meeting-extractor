"""Load and normalize meeting transcripts from common formats.

Supports plain text/markdown and WebVTT (.vtt) caption files, which are what
Zoom, Teams, and Meet export. VTT cue timestamps and numbering are stripped so
the model sees clean speaker-attributed text.
"""
from __future__ import annotations

import re
from pathlib import Path

_VTT_TIMESTAMP = re.compile(
    r"^\d{2}:\d{2}:\d{2}\.\d{3}\s*-->\s*\d{2}:\d{2}:\d{2}\.\d{3}.*$"
)
_VTT_CUE_NUMBER = re.compile(r"^\d+$")


def normalize_vtt(raw: str) -> str:
    """Strip WebVTT headers, cue numbers, and timestamp lines.

    Consecutive lines from the same speaker are kept as-is; the goal is clean
    readable dialogue, not perfect turn-merging.
    """
    lines = raw.splitlines()
    out: list[str] = []
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        if stripped == "WEBVTT" or stripped.startswith("NOTE"):
            continue
        if _VTT_TIMESTAMP.match(stripped):
            continue
        if _VTT_CUE_NUMBER.match(stripped):
            continue
        out.append(stripped)
    return "\n".join(out)


def load_transcript(path: str | Path) -> str:
    """Read a transcript file and return normalized text.

    Raises FileNotFoundError if the path doesn't exist, ValueError for an
    unsupported extension.
    """
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Transcript not found: {p}")
    suffix = p.suffix.lower()
    if suffix not in {".txt", ".md", ".vtt"}:
        raise ValueError(f"Unsupported transcript type: {suffix} (use .txt/.md/.vtt)")
    raw = p.read_text(encoding="utf-8")
    if suffix == ".vtt":
        return normalize_vtt(raw)
    return raw.strip()
