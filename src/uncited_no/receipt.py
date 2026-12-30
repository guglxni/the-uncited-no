"""The repair: no "missing" without a record of where you looked.

The fields follow the certificate in "When Absence Is Evidence" (2608.04591):
what was asked, what was read, and whether that covers the question. The rest
is ours. See docs/math/02-RECEIPTS.md.
"""

from __future__ import annotations

from .reading import Library
from .search import Search, _has, other_names

HELD = "held"
PARTLY = "not found in the parts read"
NOT_FOUND = "not found"


def make(
    term: str, lib: Library, files: list[str] | None = None, also: list[str] | None = None, k: int = 10, use_names: bool = True
) -> dict:
    """Search for a term and say what may be claimed about it."""
    readable = {f["file"]: f for f in lib.files}
    broken = {u["file"]: u["why"] for u in lib.unread}
    asked = list(files) if files else [*readable, *(b for b in broken if b not in readable)]
    listed = other_names(term, whole=True) if use_names else []
    searched = list(dict.fromkeys([term, *(also or []), *listed]))
    passages = [p for p in lib.passages if p.file in asked]
    hits = Search(Library(passages=passages)).closest(term, searched[1:], max(k, 50))
    near = {(h.passage.file, h.passage.n): h.rank for h in hits}
    found = []
    for p in passages:
        used = [n for n in searched if _has(n, p.text)]
        if used:
            found.append({"names": used, "file": p.file, "passage": p.n, "under": p.where, "text": p.text})
    found.sort(key=lambda f: near.get((f["file"], f["passage"]), 10**6))
    unread = [{"file": f, "why": broken.get(f, "not among the files given")} for f in asked if f in broken or f not in readable]
    covers = not unread and bool(passages) and len(searched) >= 2
    result = HELD if found else NOT_FOUND if covers else PARTLY
    return {
        "asked": {"term": term, "files": asked},
        "read": {"files": [readable[f] for f in asked if f in readable], "unread": unread},
        "searched": searched,
        "found": found[:k],
        "lines_found": len(found),
        "closest": [{"file": h.passage.file, "passage": h.passage.n, "under": h.passage.where, "text": h.passage.text} for h in hits[:k]],
        "covers_question": covers,
        "result": result,
        "say": say(term, result, asked, searched, unread, len(found)),
    }


def say(term: str, result: str, asked: list[str], searched: list[str], unread: list[dict], n: int) -> str:
    """The only sentence a report may use about this term."""
    where = asked[0] if len(asked) == 1 else f"{len(asked)} files"
    if result == HELD:
        return f"Do not say {term!r} is missing. {n} line(s) in {where} use its name. Read them first."
    tried = ", ".join(repr(s) for s in searched)
    if result == NOT_FOUND:
        return f"{term!r} was not found in {where}. Searched for: {tried}. All of it was read."
    why = f"Not read: {', '.join(u['file'] for u in unread)}. " if unread else ""
    why += "Only one name was searched. " if len(searched) < 2 else ""
    return f"{term!r} was not found in the parts read of {where}. {why}Searched for: {tried}."


def allowed(receipt: dict | None) -> bool:
    """May a report say this term was not found at all? Never without a receipt."""
    return bool(receipt) and receipt["result"] != HELD
