"""Find the sentences where a report says something is missing."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

from .reading import Library, Passage

SAYS_MISSING = re.compile(
    r"\b(omit(?:s|ted|ting)?|omissions?|missing|lack(?:s|ed|ing)?|absent|absence of|silent(?: on)?"
    r"|undefined|undisclosed|unspecified"
    r"|fail(?:s|ed|ing|ure)? to (?:include|address|define|contain|specify|provide|mention|incorporate|state)"
    r"|fails? to (?:\w+ly )(?:include|address|define|contain|specify|provide|mention|incorporate|state)"
    r"|(?:does|do|did) not (?:\w+ly )?(?:contain|include|address|define|provide|specify|mention|state|identify|reference)"
    r"|(?:is|are|was|were) not (?:\w+ly )?(?:included|addressed|defined|provided|specified|mentioned|stated|present|found)"
    r"|not (?:specified|addressed|provided|included|found|stated|mentioned|present)"
    r"|contains? no|no (?:\w+ )?(?:provision|clause|requirement|mention|reference|language|definition)s?"
    r"|without (?:any|defining|specifying|including))\b",
    re.I,
)

# A full stop after one of these doesn't end a sentence.
_SHORT = r"(?:\b(?:No|Nos|Inc|Ltd|Corp|Co|LLC|v|vs|Art|Sec|Mr|Ms|Mrs|Dr|cf|e\.g|i\.e|U\.S|Case M)|\bM)"
_END = re.compile(r"(?<=[.;?!])[\"”*)\]]*\s+(?=[A-Z0-9\"“*(\[])")


def sentences(text: str) -> list[str]:
    text = re.sub(r"<br\s*/?>", " ; ", text)
    out, start = [], 0
    for m in _END.finditer(text):
        if re.search(_SHORT + r"\.$", text[: m.start()]):
            continue
        out.append(text[start : m.end()].strip())
        start = m.end()
    out.append(text[start:].strip())
    return [s for s in out if s]


@dataclass(frozen=True)
class Claim:
    id: str
    file: str
    passage: int
    text: str
    signal: str
    context: str

    @property
    def query(self) -> str:
        """What to search for: the sentence, or its table row if it is only "Omitted"."""
        return self.text if len(self.text) > 25 or not self.context else self.context


def find(report: Library, context: int = 420) -> list[Claim]:
    """Every distinct sentence that says something is missing, in report order.

    This casts a wide net on purpose. A person decides which are really claims
    that a document lacks something.
    """
    seen, out = set(), []
    for p in report.passages:
        cells = p.text.split(" | ") if " | " in p.text else [p.text]
        for cell in cells:
            for s in sentences(cell):
                hit = SAYS_MISSING.search(s)
                key = re.sub(r"\W+", " ", s).lower().strip()
                if not hit or key in seen:
                    continue
                seen.add(key)
                around = p.text if len(cells) > 1 or len(s) < 60 else ""
                out.append(Claim(claim_id(p, s), p.file, p.n, s, hit.group(0), around[:context]))
    return out


def claim_id(p: Passage, sentence: str) -> str:
    return hashlib.sha256(f"{p.file}\n{p.n}\n{sentence}".encode()).hexdigest()[:10]
