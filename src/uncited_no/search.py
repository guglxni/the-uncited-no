"""Find the passages closest to a claim. The maths is in docs/math/01-SEARCH.md."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from importlib import resources
from pathlib import Path

import bm25s
import Stemmer

from .claims import SAYS_MISSING
from .reading import Library, Passage

K1, B = 1.5, 0.75
STEM = Stemmer.Stemmer("english")  # so "omits floors" also finds "floor"
FUSE = 60  # the constant k in reciprocal rank fusion


def names() -> list[list[str]]:
    """Groups of names for the same term, from data/names.json."""
    here = Path(__file__).resolve().parents[2] / "data" / "names.json"
    raw = here.read_text() if here.exists() else (resources.files("uncited_no") / "names.json").read_text()
    return json.loads(raw)["groups"]


def _has(phrase: str, text: str) -> bool:
    """Is the phrase there as whole words? A plural s is fine."""
    return re.search(rf"(?<!\w){re.escape(phrase)}s?(?!\w)", text, re.I) is not None


def other_names(text: str, groups: list[list[str]] | None = None, whole: bool = False) -> list[str]:
    """Other names for any term that the text uses.

    For a claim, names it already contains add nothing. For a receipt, `whole`
    keeps them: "interest rate floor" contains "Floor", and the contract's own
    heading is just "Floor".
    """
    found: list[str] = []
    for group in groups if groups is not None else names():
        if any(_has(name, text) for name in group):
            skip = (lambda n: n.lower() == text.lower()) if whole else (lambda n: _has(n, text))
            found += [n for n in group if not skip(n) and n not in found]
    return found


@dataclass(frozen=True)
class Hit:
    passage: Passage
    rank: int
    score: float
    query: str  # the query that placed it highest


class Search:
    def __init__(self, lib: Library):
        self.passages = lib.passages
        self.index = None
        if self.passages:
            self.index = bm25s.BM25(method="lucene", k1=K1, b=B)
            self.index.index(_tokens([p.text for p in self.passages]), show_progress=False)

    def once(self, query: str, k: int = 50) -> list[tuple[int, float]]:
        """One BM25 search: passage number and score, best first, no zero scores."""
        if self.index is None or not query.strip():
            return []
        known = [t for t in words(query) if t in self.index.vocab_dict]
        if not known:
            return []
        scores = self.index.get_scores(known)
        order = sorted(range(len(scores)), key=lambda i: (-scores[i], i))[:k]
        return [(i, float(scores[i])) for i in order if scores[i] > 0]

    def closest(self, claim: str, also: list[str] | None = None, k: int = 10) -> list[Hit]:
        """The k closest passages to the claim and to each other name, fused."""
        queries = [claim, *(also or [])]
        fused: dict[int, float] = {}
        best: dict[int, tuple[int, str]] = {}
        for q in queries:
            for rank, (i, _) in enumerate(self.once(q), 1):
                fused[i] = fused.get(i, 0.0) + 1 / (FUSE + rank)
                if i not in best or rank < best[i][0]:
                    best[i] = (rank, q)
        order = sorted(fused, key=lambda i: (-fused[i], i))[:k]
        return [Hit(self.passages[i], n, fused[i], best[i][1]) for n, i in enumerate(order, 1)]


def _tokens(texts: list[str]):
    return bm25s.tokenize(texts, stopwords="en", stemmer=STEM, show_progress=False)


def words(text: str) -> list[str]:
    """The words that count for the search: no common words, endings cut off."""
    return bm25s.tokenize([text], stopwords="en", stemmer=STEM, show_progress=False, return_ids=False)[0]


_DULL = {"doc", "docx", "xlsx", "pptx", "eml", "txt", "md", "v1", "v2", "final", "the", "of", "and", "to", "for", "in", "re"}


def target(claim: str, lib: Library, usual: str = "") -> str:
    """The file a claim is most likely about, judged by the words in file names.

    "The draft omits the floor" is about draft-credit-agreement.docx. Searching
    that file alone matters: with every file in one pile, the term sheet's own
    floor crowds out the line that proves the claim wrong. A person can change
    the choice on the marking sheet.
    """
    # What does the omitting comes before the verb: "The draft omits ... agreed in
    # the Term Sheet" is about the draft. So words before it count five times more.
    ends = [m.start() for m in SAYS_MISSING.finditer(claim)]
    before = set(re.findall(r"[a-z0-9]+", claim[: ends[-1]].lower())) if ends else set()
    said = set(re.findall(r"[a-z0-9]+", claim.lower()))
    best, best_score = "", (-1.0, 0)
    for f in lib.files:
        words = set(re.findall(r"[a-z0-9]+", Path(f["file"]).stem.lower())) - _DULL
        weight = sum(1.0 if w in before else 0.2 if w in said else 0.0 for w in words)
        score = (weight / len(words) if words else 0.0, f["passages"])
        if score > best_score:
            best, best_score = f["file"], score
    return usual if usual and best_score[0] < 0.33 else best


def usual_file(texts: list[str], lib: Library) -> str:
    """The file that most of a report's claims are about, for claims that name none."""
    picks = [target(t, lib) for t in texts]
    return max(dict.fromkeys(picks), key=picks.count) if picks else ""


def beside(claim: str, lib: Library, file: str = "", also: list[str] | None = None, k: int = 10, others: int = 3, usual: str = "") -> dict:
    """What goes beside a claim: k lines from its file, and a few from the rest.

    The rest matters too. In the merger case the false "silent" came from a
    spreadsheet in the same folder, and this is where that shows up.
    """
    file = file or target(claim, lib, usual)
    names_used = list(dict.fromkeys([*(also or []), *other_names(claim)]))
    here = Library(passages=lib.of(file))
    rest = Library(passages=[p for p in lib.passages if p.file != file])
    return {
        "file": file,
        "names": names_used,
        "closest": Search(here).closest(claim, names_used, k),
        "elsewhere": Search(rest).closest(claim, names_used, others),
    }
