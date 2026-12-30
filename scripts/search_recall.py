"""How often does the search find a clause that is there?

Uses CUAD: 510 real contracts where lawyers marked the clauses. For each marked
clause we search the contract by the clause's name and ask whether a marked
passage is among the first 10 and the first 20.

Usage: uv run python scripts/search_recall.py path/to/CUADv1.json [--no-names]
"""

import argparse
import json
import re
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

from uncited_no.reading import Library, Passage
from uncited_no.search import Search, other_names
from uncited_no.stats import clustered

# Facts about the document, not clauses somebody could call missing.
NOT_CLAUSES = {"Document Name", "Parties", "Agreement Date", "Effective Date", "Expiration Date"}


def passages(text: str) -> list[tuple[int, int, str]]:
    out = []
    for m in re.finditer(r"[^\n]+", text):
        if len(m.group().strip()) >= 3:
            out.append((m.start(), m.end(), m.group().strip()))
    return out


def one(contract: dict, use_names: bool) -> list[tuple[str, int, int, bool]]:
    para = contract["paragraphs"][0]
    lines = passages(para["context"])
    found = Search(Library(passages=[Passage("c", i, t) for i, (_, _, t) in enumerate(lines)]))
    out = []
    for qa in para["qas"]:
        kind = qa["id"].split("__")[-1]
        if kind in NOT_CLAUSES or not qa["answers"]:
            continue
        marked = {i for i, (s, e, _) in enumerate(lines) for a in qa["answers"]
                  if a["answer_start"] < e and a["answer_start"] + len(a["text"]) > s}
        if not marked:
            continue
        name = kind.replace("-", " ")
        hits = found.closest(f"The agreement does not include {name}", other_names(name) if use_names else None, 20)
        ranks = [h.rank for h in hits if h.passage.n in marked]
        first = min(ranks, default=99)
        out.append((kind, int(first <= 10), int(first <= 20), len(lines)))
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cuad", type=Path)
    p.add_argument("--no-names", action="store_true")
    a = p.parse_args()
    contracts = json.loads(a.cuad.read_text())["data"]
    with ProcessPoolExecutor() as pool:
        rows = list(pool.map(partial(one, use_names=not a.no_names), contracts, chunksize=8))
    rows = [r for r in rows if r]
    for name, col in (("first 10", 1), ("first 20", 2)):
        c = clustered([[x[col] for x in r] for r in rows])
        print(f"{name}: {c['x']} of {c['n']} = {c['share']:.1%}, range {c['low']:.1%} to {c['high']:.1%}, {c['reports']} contracts")
    sizes = sorted(r[0][3] for r in rows)
    print(f"Passages in a contract: middle value {sizes[len(sizes) // 2]}, largest {sizes[-1]}")
    long = [r for r in rows if r[0][3] >= 100]
    c = clustered([[x[1] for x in r] for r in long])
    print(f"Contracts with 100 passages or more, first 10: {c['x']} of {c['n']} = {c['share']:.1%}, {c['reports']} contracts")
    by = defaultdict(list)
    for r in rows:
        for x in r:
            by[x[0]].append(x[1])
    print("Weakest clauses, first 10:")
    for k, v in sorted(by.items(), key=lambda kv: sum(kv[1]) / len(kv[1]))[:8]:
        print(f"  {k}: {sum(v)} of {len(v)} = {sum(v) / len(v):.0%}")


if __name__ == "__main__":
    main()
