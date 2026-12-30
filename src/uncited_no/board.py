"""Look in the saved notes that an Irys run leaves behind (blackboard_*.json)."""

from __future__ import annotations

import json
from pathlib import Path

from .claims import SAYS_MISSING
from .search import _has, other_names


def notes(board: Path, term: str, also: list[str] | None = None) -> list[dict]:
    """Every saved note that uses the term, and whether it says "missing"."""
    data = json.loads(Path(board).read_text(encoding="utf-8"))
    entries = data.get("entries", data)
    entries = list(entries.values()) if isinstance(entries, dict) else entries
    searched = [term, *(also or []), *other_names(term, whole=True)]
    out = []
    for e in entries:
        text = e.get("content", "")
        if not any(_has(n, text) for n in searched):
            continue
        source = e.get("source") or {}
        out.append({
            "id": e.get("id"), "type": e.get("type"), "by": (e.get("created_by") or {}).get("worker_id"),
            "file": source.get("document"), "section": source.get("section"),
            "says_missing": bool(SAYS_MISSING.search(text)), "text": " ".join(text.split()),
        })
    return out


def unsourced(board: Path) -> dict:
    """How many notes of each type name no source file."""
    data = json.loads(Path(board).read_text(encoding="utf-8"))
    entries = data.get("entries", data)
    entries = list(entries.values()) if isinstance(entries, dict) else entries
    out: dict[str, dict] = {}
    for e in entries:
        row = out.setdefault(e.get("type", "?"), {"notes": 0, "no_source": 0})
        row["notes"] += 1
        row["no_source"] += not (e.get("source") or {}).get("document")
    return out
