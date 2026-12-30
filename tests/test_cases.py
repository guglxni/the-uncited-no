"""The five known cases must be true, word for word, in the files we ship."""

import json
from pathlib import Path

import pytest

from uncited_no import board, claims, reading, search

ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads((ROOT / "data/cases.json").read_text())["cases"]
MARK = {1: "Term Loans, 0.50%", 2: "Equity Cure. Notwith", 3: "Most Favored Nation. If", 4: "financial resources and proven", 5: "independent of and unconnected"}


@pytest.fixture(scope="module", params=CASES, ids=lambda c: c["term"])
def case(request):
    c = request.param
    return c, reading.read([ROOT / "examples" / c["report"] / "report"]), reading.read([ROOT / "examples" / c["report"] / "sources"])


def test_the_report_says_it(case):
    c, report, _ = case
    assert any(c["says"] in p.text for p in report.passages)


def test_the_document_has_it(case):
    c, _, lib = case
    lines = [p.text for p in lib.of(c["document"])]
    assert any(c["line"] in t for t in lines)
    assert any(c["short"] in t for t in lines)
    if "also" in c:
        assert any(c["also"]["line"] in t for t in lines)


def test_a_contradiction_is_really_in_the_report(case):
    c, report, _ = case
    assert (c["kind"] == "contradicts") == bool(c["report_elsewhere"])
    if c["report_elsewhere"]:
        assert any(c["report_elsewhere"] in p.text for p in report.passages)


def test_a_copied_error_is_really_in_the_other_file(case):
    c, _, lib = case
    if c["origin"] == "copied":
        assert any(c["copied_from"]["line"] in p.text for p in lib.of(c["copied_from"]["file"]))


def test_the_saved_notes_held_both(case):
    c, _, _ = case
    file = ROOT / "examples" / c["report"] / "notes.json"
    entries = json.loads(file.read_text())["entries"]
    ids = {e["id"] for e in entries}
    assert set(c["right_notes"]) <= ids and set(c["wrong_notes"]) <= ids
    if c["origin"] == "unsourced":
        assert any(e["id"] == c["wrong_notes"][-1] and not (e["source"] or {}).get("document")
                   and e["created_by"]["worker_id"] == "state_conversion_reviewer" for e in entries)


def test_the_search_puts_the_line_in_the_first_ten(case):
    c, report, lib = case
    found = claims.find(report)
    usual = search.usual_file([x.query for x in found], lib)
    said = [x for x in found if c["says"] in x.text]
    assert said, "the claim finder missed it"
    b = search.beside(said[0].query, lib, usual=usual)
    assert b["file"] == c["document"]
    ranks = [h.rank for h in b["closest"] if MARK[c["id"]] in h.passage.text]
    assert ranks and ranks[0] <= 10


def test_full_marks_and_no_question_about_the_floor():
    scores = json.loads((ROOT / "examples/credit/scores.json").read_text())
    assert (scores["n_passed"], scores["n_criteria"]) == (40, 40)
    floor = [r["title"] for r in scores["criteria_results"] if "floor" in r["title"].lower()]
    assert floor and all("Revolver" in t for t in floor)
    merger = json.loads((ROOT / "examples/merger/scores.json").read_text())
    assert (merger["n_passed"], merger["n_criteria"]) == (56, 61)


def test_notes_reader():
    found = board.notes(ROOT / "examples/credit/notes.json", "interest rate floor")
    assert any(n["id"] == "e78" and not n["says_missing"] for n in found)
    assert any(n["id"] == "e550" and n["says_missing"] for n in found)
