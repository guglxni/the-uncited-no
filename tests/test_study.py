"""The draw, the marks and the numbers."""

import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

import docx
import pytest

from uncited_no import cli, marking, paper, sample, stats

ROOT = Path(__file__).resolve().parents[1]


def test_twenty_is_the_first_half_of_forty():
    rows = [{"task": f"real-estate/review-{i}", "order": sample.order(sample.SEED, f"review-{i}")} for i in range(90)]
    assert sample.draw(rows, 20) == sample.draw(rows, 40)[:20]
    assert sample.draw(list(reversed(rows)), 40) == sample.draw(rows, 40)


def test_the_order_never_changes():
    assert sample.order("a", "b") == __import__("hashlib").sha256(b"a\nb").hexdigest()


def test_wilson_matches_the_worked_examples():
    for x, n, low, high in ((16, 160, 6.25, 15.63), (8, 80, 5.15, 18.51), (0, 160, 0.0, 2.34), (5, 5, 56.55, 100.0), (0, 20, 0.0, 16.11)):
        a, b = stats.wilson(x, n)
        assert (round(100 * a, 2), round(100 * b, 2)) == (low, high)


def test_claims_from_one_report_count_for_less():
    alike = [[1, 1, 1, 1]] * 4 + [[0, 0, 0, 0]] * 36
    mixed = [[1, 0, 0, 0]] * 16 + [[0, 0, 0, 0]] * 24
    a, b = stats.clustered(alike), stats.clustered(mixed)
    assert a["share"] == b["share"] == 0.1
    assert abs(a["design_effect"] - 4) < 1e-9 and abs(a["effective_n"] - 40) < 1e-9
    assert b["design_effect"] == 1
    assert a["high"] - a["low"] > b["high"] - b["low"]
    low, high = stats.bootstrap(alike)
    assert low <= 0.1 <= high


def test_none_seen_is_the_exact_rule_of_three():
    assert round(stats.none_seen(160), 4) == 0.0185
    assert abs(stats.none_seen(160) - 3 / 160) < 0.001


def test_kappa_by_hand():
    first = ["true"] * 25 + ["false"] * 15
    second = ["true"] * 23 + ["false"] * 2 + ["true"] * 1 + ["false"] * 14
    k = stats.kappa(first, second)
    assert k["agree"] == 37 / 40 and abs(k["chance"] - 0.525) < 1e-12 and round(k["kappa"], 3) == 0.842


def test_direction_and_closure():
    assert stats.direction(1, 3, 4) == -0.5
    c = stats.closure(2, 10, 1, 10)
    assert (c["over"], c["under"]) == (0.2, 0.1) and abs(c["balanced"] - 0.85) < 1e-12


def mark(i, task, term, verdict, kind="", **more):
    return {"id": i, "task": task, "term": term, "verdict": verdict, "kind": kind, "line": "x" if verdict == "false" else "", "weight": "", "origin": "", "notes_had_it": "", **more}


def test_tally_keeps_the_two_kinds_apart():
    marks = [mark("1", "a", "floor", "false", "throughout"), mark("2", "a", "cure", "false", "contradicts"), mark("3", "b", "cap", "true"),
             mark("4", "b", "cap", "same_term"), mark("5", "b", "x", "not_a_claim"), mark("6", "b", "notice", "unclear")]
    t = stats.tally(marks, ["a", "b", "c"])
    assert (t["wrong_throughout"]["x"], t["contradicts_itself"]["x"], t["claims"], t["unclear"]) == (1, 1, 4, 1)
    assert t["reports"] == 3 and t["reports_with_no_claims"] == 1 and t["reports_hit"]["x"] == 1


def test_tally_refuses_bad_marks():
    with pytest.raises(ValueError, match="once per report"):
        stats.tally([mark("1", "a", "Floor", "true"), mark("2", "a", "floor", "true")])
    with pytest.raises(ValueError, match="needs a kind"):
        stats.tally([mark("1", "a", "floor", "false")])


@pytest.fixture
def small_study(tmp_path, monkeypatch):
    """A pretend release and benchmark, laid out like the real ones."""
    def write(path, lines):
        path.parent.mkdir(parents=True, exist_ok=True)
        d = docx.Document()
        for line in lines:
            d.add_paragraph(line)
        d.save(path)

    tasks = {
        "real-estate/review-lease": (3, 3), "real-estate/draft-lease": (3, 3), "corporate-ma/compare-terms": (2, 2),
        "corporate-ma/review-lease": (3, 3), "banking-finance/identify-gaps": (4, 5),
        "banking-finance/compare-credit-agreement-to-commitment-letter": (40, 40), "tax/review-return": (1, 1),
    }
    for task, (passed, total) in tasks.items():
        run = tmp_path / "release" / task
        write(run / "output/memo.docx", ["The draft lease omits the governing law clause.", "The draft lease is silent on parking.", "Rent is 100."])
        (run / "scores.json").write_text(json.dumps({"task": task, "n_criteria": total, "n_passed": passed}))
        write(tmp_path / "refs/harvey-labs/tasks" / task / "documents/draft-lease.docx", ["Section 9 Governing law", "This lease is governed by the laws of Texas.", "Rent is 100."])
    monkeypatch.chdir(tmp_path)
    return tmp_path


def test_frame_draw_mark_tally(small_study, capsys):
    cli.main(["frame", "--want", "2"])
    frame = sample.read_csv(small_study / "study/frame.csv")
    # draft tasks, near misses, other areas, the known case and the second copy are out
    assert {r["task"].split("/")[1] for r in frame} == {"review-lease", "compare-terms"} and len(frame) == 2
    cli.main(["draw", "-n", "2"])
    desk = marking.Desk(small_study / "study/claims.json", small_study / "study/marks.csv")
    q = desk.queue()
    assert len(q["reports"]) == 2 and all(len(r["claims"]) == 2 for r in q["reports"])
    for i, c in desk.claims.items():
        shown = desk.claim(i)
        assert shown["target"] == "draft-lease.docx"
        if "governing law" in c["text"]:
            assert any("laws of Texas" in h["text"] or "Governing law" in h["text"] for h in shown["closest"])
            assert desk.save({"id": i, "term": "governing law", "verdict": "false"}) != ""
            assert desk.save({"id": i, "term": "governing law", "verdict": "false", "kind": "throughout", "weight": "material", "line": "governed by the laws of Texas"}) == ""
        else:
            assert desk.save({"id": i, "term": "Governing law", "verdict": "true"}) in ("", "That term is already marked for this report. Use 'Same term again'.")
            assert desk.save({"id": i, "term": "parking", "verdict": "true"}) == ""
    again = marking.Desk(small_study / "study/claims.json", small_study / "study/marks.csv")
    assert len(again.marks) == 4, "marks must survive a restart"
    cli.main(["tally"])
    out = json.loads((small_study / "study/results.json").read_text())
    assert out["wrong_throughout"]["x"] == 2 and out["wrong_throughout"]["n"] == 4 and out["material"] == 2
    assert "2 of 4" in capsys.readouterr().out
    cli.main(["repair-test", "study/marks.csv"])
    said = capsys.readouterr().out
    assert "stopped: 2 of 2" in said and "held up without need: 0 of 2" in said


def test_the_known_cases_and_the_command_line(monkeypatch, capsys):
    monkeypatch.chdir(ROOT)
    cli.main(["repair-test"])
    said = capsys.readouterr().out
    assert "stopped: 5 of 5" in said and "held up without need: 0 of 20" in said
    cli.main(["repair-test", "--plain"])
    assert "stopped: 4 of 5" in capsys.readouterr().out
    with pytest.raises(SystemExit) as stop:
        cli.main(["receipt", "equity cure", "examples/credit/sources", "--file", "draft-credit-agreement.docx"])
    assert stop.value.code == 3 and "Do not say" in capsys.readouterr().out
    with pytest.raises(SystemExit) as stop:
        cli.main(["receipt", "Dutch auction", "examples/credit/sources", "--file", "draft-credit-agreement.docx"])
    assert stop.value.code == 0 and "not found" in capsys.readouterr().out
    cli.main(["check", "examples/merger/report", "examples/merger/sources", "--json"])
    rows = json.loads(capsys.readouterr().out)
    assert len(rows) == 50 and all(r["looked_in"] for r in rows)
    cli.main(["tools", "data/replies-example.csv"])
    assert "Made-up tool: called 2 of 5 present terms missing (40%), 1 of 5 missing terms present (20%), direction -0.33" in capsys.readouterr().out


def test_the_paper_refuses_gaps(tmp_path):
    (tmp_path / "paper").mkdir()
    (tmp_path / "paper/facts.json").write_text('{"repo": null}')
    with pytest.raises(SystemExit) as stop:
        paper.build("pdf", root=tmp_path)
    assert "facts.json: repo" in str(stop.value) and "results.json" in str(stop.value)


def test_without_a_count_the_paper_says_so(tmp_path):
    (tmp_path / "paper").mkdir()
    (tmp_path / "paper/facts.json").write_text('{"repo": "x", "count": "not finished", "marked_by": null, "minutes_per_claim": null}')
    assert paper.gaps(tmp_path) == []
    assert not any(c.isdigit() for c in paper.NO_COUNT)
    (tmp_path / "study").mkdir()
    (tmp_path / "study/results.json").write_text("{}")
    assert "not finished" in paper.gaps(tmp_path)[0]


def test_the_finding_never_adds_the_two_kinds():
    marks = [mark(str(i), f"r{i % 4}", f"t{i}", "false", "throughout" if i < 3 else "contradicts") if i < 5 else mark(str(i), f"r{i % 4}", f"t{i}", "true") for i in range(16)]
    said = paper.finding(stats.tally(marks))
    assert "3 of the 16" in said and "2 more clashed" in said
    none = paper.finding(stats.tally([mark("1", "a", "x", "true")]))
    assert "none of the 1" in none


def test_spare_areas_come_in_only_when_needed(small_study):
    rows, areas = sample.frame_with_spares(small_study / "release", small_study / "refs/harvey-labs", 2)
    assert areas == sample.AREAS and len(rows) == 2
    _, more = sample.frame_with_spares(small_study / "release", small_study / "refs/harvey-labs", 99)
    assert more == sample.AREAS + sample.SPARE_AREAS


def test_second_look_takes_every_false_one():
    marks = [mark(str(i), "a", f"t{i}", "true") for i in range(60)] + [mark("f", "a", "f", "false", "throughout"), mark("u", "a", "u", "unclear"), mark("n", "a", "n", "not_a_claim")]
    ids = sample.recheck(marks)
    assert {"f", "u"} <= set(ids) and "n" not in ids and len(ids) == 22


def test_the_server_saves_and_refuses_strangers(small_study):
    cli.main(["frame", "--want", "2"])
    cli.main(["draw", "-n", "2"])
    desk = marking.Desk(small_study / "study/claims.json", small_study / "study/marks.csv")
    server = marking.serve(desk, 8799)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:8799"
    try:
        assert b"The report says" in urllib.request.urlopen(base).read()
        cid = next(iter(desk.claims))
        shown = json.loads(urllib.request.urlopen(f"{base}/api/claim?id={cid}").read())
        assert shown["files"] == ["draft-lease.docx"]
        body = json.dumps({"id": cid, "term": "a", "verdict": "unclear"}).encode()
        ok = urllib.request.Request(f"{base}/api/mark", body, {"Content-Type": "application/json"})
        assert json.loads(urllib.request.urlopen(ok).read()) == {"saved": True}
        for headers in ({"Content-Type": "text/plain"}, {"Content-Type": "application/json", "Host": "evil.example"}):
            with pytest.raises(urllib.error.HTTPError):
                urllib.request.urlopen(urllib.request.Request(f"{base}/api/mark", body, headers))
    finally:
        server.shutdown()
        server.server_close()


def test_four_terms_are_enough_and_the_second_look_is_blind(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/draft.txt").write_text("Rent is 100.")
    said = [{"id": f"c{i}", "file": "memo.docx", "passage": i, "text": f"The draft omits item {i}.", "word": "omits", "context": "", "query": f"item {i}"} for i in range(6)]
    (tmp_path / "claims.json").write_text(json.dumps({"reports": [{"task": "a/review-x", "output": str(tmp_path / "docs"), "documents": str(tmp_path / "docs"), "claims": said}]}))
    desk = marking.Desk(tmp_path / "claims.json", tmp_path / "marks.csv")
    for i in range(4):
        assert not desk.queue()["reports"][0]["full"]
        assert desk.save({"id": f"c{i}", "term": f"item {i}", "verdict": "true"}) == ""
    assert desk.queue()["reports"][0]["full"]
    second = marking.Desk(tmp_path / "claims.json", tmp_path / "recheck.csv", only=["c0"], blind=True)
    assert second.claim("c0")["mark"] is None and second.queue()["blind"]
    assert second.save({"id": "c0", "term": "item 0", "verdict": "unclear"}) == ""
    assert sample.read_csv(tmp_path / "marks.csv")[0]["verdict"] == "true", "the first answers stay as they were"
