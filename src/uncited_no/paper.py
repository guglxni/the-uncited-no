"""Build the PDF and the picture with Typst. No number is typed by hand."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path.cwd()


def finding(r: dict | None) -> str:
    """The one-sentence finding, whichever way the count goes."""
    if r is None:
        return ""
    w, c = r["wrong_throughout"], r["contradicts_itself"]
    if not w["n"]:
        return ""
    start = f"In {r['reports']} AI legal reports with full marks on a public benchmark, "
    more = f"{c['x']} more clashed with a correct line in the same report" if c["x"] else "none of the rest contradicted itself"
    if w["x"] == 0:
        return start + f"none of the {w['n']} \u201cit\u2019s missing\u201d claims I checked was wrong throughout, and {more}."
    return start + f"{w['x']} of the {w['n']} \u201cit\u2019s missing\u201d claims I checked were wrong throughout, and {more}."


NO_COUNT = (
    "Irys publishes example reports from its open source research system. Two of them call five terms missing "
    "that the source documents contain. One of the two had full marks."
)
ONLY_WITH_A_COUNT = {"marked_by", "minutes_per_claim", "new_false_stopped", "checked_every_claim_myself"}


def gaps(root: Path) -> list[str]:
    """What the paper still needs. Without a count, it must say so: "count": "not finished" in facts.json."""
    out = []
    facts = json.loads((root / "paper/facts.json").read_text())
    counted = facts.get("count") != "not finished"
    out += [f"paper/facts.json: {k}" for k, v in facts.items()
            if v in (None, "", False) and (counted or k not in ONLY_WITH_A_COUNT)]
    if not counted:
        if (root / "study/results.json").exists():
            out.append('paper/facts.json still says the count is "not finished", and study/results.json exists')
        return out
    if not (root / "study/results.json").exists():
        out.append("study/results.json (run: uv run uncited-no tally)")
    else:
        r = json.loads((root / "study/results.json").read_text())
        if not r["wrong_throughout"]["n"]:
            out.append("study/results.json has no marked claims")
        if "second_look" not in r:
            out.append("the second look (run: uv run uncited-no mark --second, then tally)")
    return out


def build(kind: str, draft: bool = False, root: Path | None = None) -> str:
    try:
        import typst
    except ImportError:
        sys.exit("The paper needs Typst. Run: uv sync --extra paper")
    root = root or ROOT
    (root / "out").mkdir(exist_ok=True)
    if kind == "picture":
        out = root / "out/picture.png"
        typst.compile(root / "paper/picture.typ", output=out, root=root, format="png", ppi=144.0)
        return f"Saved {out}"
    missing = gaps(root)
    if missing and not draft:
        sys.exit("The paper isn't ready. Still needed:\n  " + "\n  ".join(missing) + "\nTo see it with the gaps marked, add --draft")
    results = root / "study/results.json"
    r = json.loads(results.read_text()) if results.exists() else None
    out = root / ("out/draft.pdf" if missing else "out/the-uncited-no.pdf")
    typst.compile(root / "paper/paper.typ", output=out, root=root,
                  sys_inputs={"results": "yes" if r else "no", "finding": finding(r) if r else NO_COUNT if not missing else "", "draft": "yes" if missing else "no"})
    size = out.stat().st_size / 1e6
    return f"Saved {out} ({size:.2f} MB; the form takes 5)" + (f"\n{len(missing)} gaps are marked in red." if missing else "")
