"""Draw the sample. The maths is in docs/math/04-SAMPLING.md."""

from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path

SEED = "the-uncited-no/v1"
AREAS = ["corporate-ma", "intellectual-property", "real-estate", "banking-finance", "antitrust-competition"]
# Used in this order only if the five areas hold too few reports. Fixed before the draw.
SPARE_AREAS = ["corporate-governance", "data-privacy-cybersecurity", "international-trade-sanctions", "healthcare-life-sciences", "environmental-esg"]
VERBS = ("compare", "review", "identify", "analyze", "extract")
# These two found the problem, so they can't also measure it. The first is in LAB twice.
LEFT_OUT = {"compare-credit-agreement-to-commitment-letter", "compare-proposed-merger-remedies-against-precedent-commitment-decisions"}


def order(seed: str, name: str) -> str:
    """A fixed random order that anyone can recompute, and that never reshuffles."""
    return hashlib.sha256(f"{seed}\n{name}".encode()).hexdigest()


def frame(release: Path, labs: Path, areas: list[str]) -> list[dict]:
    """Every full-score review task in these areas, one row per distinct task."""
    rows, seen = [], set()
    for scores in sorted(release.rglob("scores.json")):
        data = json.loads(scores.read_text(encoding="utf-8"))
        task = data.get("task") or data.get("run_id") or ""
        area, _, slug = task.partition("/")
        total, passed = data.get("n_criteria", 0), data.get("n_passed", 0)
        if area not in areas or not slug.startswith(VERBS) or not total or passed != total:
            continue
        if slug.split("/")[0] in LEFT_OUT:
            continue
        output, documents = scores.parent / "output", labs / "tasks" / task / "documents"
        rows.append({
            "task": task, "criteria": total, "output": str(output), "documents": str(documents),
            "ready": "yes" if output.is_dir() and documents.is_dir() else "no", "order": order(SEED, slug),
        })
    rows.sort(key=lambda r: (r["order"], areas.index(r["task"].split("/")[0])))
    # The same task sits in two areas now and then. Keep the first.
    out = []
    for r in rows:
        slug = r["task"].partition("/")[2]
        if slug not in seen:
            seen.add(slug)
            out.append(r)
    return out


def frame_with_spares(release: Path, labs: Path, want: int) -> tuple[list[dict], list[str]]:
    """The five areas, plus spare areas in their fixed order until there are enough."""
    areas = list(AREAS)
    rows = frame(release, labs, areas)
    for extra in SPARE_AREAS:
        if len(rows) >= want:
            break
        areas.append(extra)
        rows = frame(release, labs, areas)
    return rows, areas


def draw(rows: list[dict], n: int) -> list[dict]:
    """The first n in the fixed order, so 20 is always the first half of 40."""
    return sorted(rows, key=lambda r: r["order"])[:n]


def shuffled(claims: list, task: str) -> list:
    """The claims of one report in a fixed random order."""
    return sorted(claims, key=lambda c: order(SEED, f"{task}\n{c.id}"))


def recheck(marks: list[dict], others: int = 20) -> list[str]:
    """Every false or unclear claim, and some of the rest, for a second look."""
    must = [m["id"] for m in marks if m["verdict"] in ("false", "unclear")]
    rest = [m["id"] for m in marks if m["verdict"] == "true"]
    rest.sort(key=lambda i: order(SEED + "/recheck", i))
    both = must + rest[:others]
    return sorted(both, key=lambda i: order(SEED + "/recheck-order", i))


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["task"])
        w.writeheader()
        w.writerows(rows)


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def slug(task: str) -> str:
    return re.sub(r"[^\w-]+", "--", task)
