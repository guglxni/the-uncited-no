"""What does Irys's own section lookup return for the five known cases?

Runs Irys's document reader and section lookup, unchanged, on the example files.
No model and no key. Needs pandoc on the path, as the example run had it.

Usage: uv run python scripts/lookup_test.py refs/irys-stateful-swarms
"""

import json
import re
import shutil
import sys
from importlib import import_module
from pathlib import Path
from types import ModuleType

HERE = Path(__file__).resolve().parent.parent
CREDIT, REMEDIES = "draft-credit-agreement.docx", "proposed-remedies-m11247.docx"
FILES = {CREDIT: HERE / "examples/credit/sources" / CREDIT, REMEDIES: HERE / "examples/merger/sources" / REMEDIES}
TERMS = [
    ("1. Interest floor, Section 1.01", CREDIT, r"Floor.{0,6} means"),
    ("1. Interest floor, Section 2.05(a)", CREDIT, r"Floor applicable to Term Loans"),
    ("2. Equity cure, Section 7.01(c)", CREDIT, r"Equity Cure\W+Notwithstanding"),
    ("3. Most Favored Nation, Section 2.15(d)", CREDIT, r"Most Favored Nation\W+If"),
    ("5. Buyer's independence, paragraph 16(c)", REMEDIES, r"\\\(c\\\) The Divestiture Purchaser shall be independent"),
    ("4. Buyer's money, paragraph 16(d)", REMEDIES, r"\\\(d\\\) The Divestiture Purchaser shall possess"),
]
ASKS = ["Section 1.01", "Section 2.05", "Section 7.01", "Section 2.15", "Article II", "Full Document"]
CUT = 24_000  # the default limit of resolve_section_text


def main(repo: str) -> None:
    # Load only the two files we need: the packages around them ask for much more.
    for package in ("irys", "irys.ingestion", "irys.swarm"):
        sys.modules[package] = module = ModuleType(package)
        module.__path__ = [str(Path(repo, "src", *package.split(".")[1:]))]
    read_docx = import_module("irys.ingestion.docx").read_docx
    # Irys moved this file on Dec 31, 2026, when it replaced the engine around it.
    moved = Path(repo, "src/section_index.py").exists()
    lookup = import_module("irys.section_index" if moved else "irys.swarm.section_index")
    build_section_index, resolve_section_text = lookup.build_section_index, lookup.resolve_section_text

    text = {name: read_docx(path)[0] for name, path in FILES.items()}
    index = {name: build_section_index(t) for name, t in text.items()}

    run = Path(repo) / "examples/compare-credit-agreement-to-commitment-letter/swarm/blackboard_iter_12_final.json"
    if run.exists():
        saved = next(d for d in json.loads(run.read_text())["documents"] if d["name"] == CREDIT)
        same = saved["headings"] == [s.name for s in index[CREDIT].sections]
        print(f"Headings found here are the ones the example run saved: {'yes' if same else 'NO'}\n")

    print("What a request returns, in the credit agreement:")
    for ask in ASKS:
        got = resolve_section_text(text[CREDIT], index[CREDIT], ask)
        holds = [label.split(",")[0][3:] for label, name, pattern in TERMS if name == CREDIT and re.search(pattern, got)]
        print(f"  {ask:14} {len(got):6} characters, holds: {', '.join(holds) or 'none of the terms'}")

    # The lookup only ever starts at the top of the file or at a heading in its
    # index, and stops after CUT characters. So a term is out of reach when no
    # start lies within CUT characters before it, whatever is asked for.
    print("\nCould any request return the term?")
    for label, name, pattern in TERMS:
        at = re.search(pattern, text[name]).start()
        nearest = max(s for s in [0, *(s.start_char for s in index[name].sections)] if s <= at)
        print(f"  {label:42} at {at:7,}, {at - nearest:7,} after the nearest start: {'yes' if at - nearest < CUT else 'no'}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    if not shutil.which("pandoc"):
        sys.exit("This needs pandoc. Without it Irys reads the file another way, and the example run had it.")
    main(sys.argv[1])
