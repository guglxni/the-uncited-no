"""Commands. `uv run uncited-no --help` lists them."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import threading
import webbrowser
from dataclasses import replace
from pathlib import Path

from . import board, claims, marking, reading, receipt, sample, search, stats

STUDY = Path("study")
ASSETS = Path("data/release-assets.json")


def _library(paths: list[str]) -> reading.Library:
    lib = reading.read(paths)
    for u in lib.unread:
        print(f"NOT READ: {u['file']}: {u['why']}", file=sys.stderr)
    if not lib.passages:
        sys.exit("Nothing readable was found. Check the paths.")
    return lib


def _show(hits: list, width: int) -> None:
    for h in hits:
        text = h.passage.text
        print(f"   {h.rank:2}. {h.passage.place()}\n       {text[:width]}{'...' if len(text) > width else ''}")


def cmd_check(a) -> None:
    """Every 'missing' in a report, with the closest lines of the documents."""
    report, lib = _library([a.report]), _library(a.sources)
    found = claims.find(report)
    usual = search.usual_file([c.query for c in found], lib)
    rows = []
    for n, c in enumerate(found, 1):
        b = search.beside(c.query, lib, a.file or "", k=a.lines, usual=usual)
        if a.json:
            rows.append({"id": c.id, "claim": c.text, "report_file": c.file, "passage": c.passage, "looked_in": b["file"], "names": b["names"],
                         "closest": marking._rows(b["closest"]), "elsewhere": marking._rows(b["elsewhere"])})
            continue
        print(f"\n[{n}/{len(found)}] {c.file}, passage {c.passage}\n  SAYS: {c.text}")
        print(f"  Closest lines in {b['file']}" + (f" (also searched: {', '.join(b['names'])})" if b["names"] else ""))
        _show(b["closest"], a.width)
        if b["elsewhere"]:
            print("  Closest in the other files")
            _show(b["elsewhere"], a.width)
    if a.json:
        print(json.dumps(rows, indent=1, ensure_ascii=False))
    else:
        print(f"\n{len(found)} sentences say something is missing. Read the lines under each. This tool doesn't decide.")


def cmd_receipt(a) -> None:
    """Search for one term and print what a report may say about it."""
    r = receipt.make(a.term, _library(a.sources) if not a.quiet else reading.read(a.sources), a.file or None, a.also)
    if a.json:
        print(json.dumps(r, indent=1, ensure_ascii=False))
    else:
        print(r["say"])
        for h in (r["found"] or r["closest"])[:5]:
            print(f"  {h['file']}, passage {h['passage']}: {h['text'][:260]}")
    sys.exit(3 if r["result"] == receipt.HELD else 0)


def cmd_notes(a) -> None:
    """What an Irys run's saved notes say about a term."""
    found = board.notes(Path(a.board), a.term, a.also)
    for n in found:
        flag = "SAYS MISSING" if n["says_missing"] else "            "
        print(f"{flag} {n['id']:>7} {n['type']:<11} {n['file'] or 'NO SOURCE'}: {n['text'][:220]}")
    print(f"\n{len(found)} notes, {sum(n['says_missing'] for n in found)} say something is missing.")
    print("Notes with no source, by type:", {k: f"{v['no_source']} of {v['notes']}" for k, v in board.unsourced(Path(a.board)).items()})


def cmd_verify(a) -> None:
    """Compare downloaded release files with their published SHA-256."""
    listed = {x["name"]: x for x in json.loads(ASSETS.read_text())["assets"]}
    bad = 0
    files = sorted(p for p in Path(a.folder).iterdir() if p.is_file() and p.name in listed)
    for p in files:
        ok = hashlib.sha256(p.read_bytes()).hexdigest() == listed[p.name]["sha256"]
        bad += not ok
        print(("ok      " if ok else "WRONG   ") + p.name)
    if not files:
        sys.exit("No release files in that folder.")
    sys.exit(1 if bad else 0)


def cmd_frame(a) -> None:
    """List every report that could be drawn."""
    rows, areas = sample.frame_with_spares(Path(a.release), Path(a.labs), a.want)
    if not rows:
        sys.exit("No full-score review tasks found. Is the release unzipped in that folder?")
    sample.write_csv(STUDY / "frame.csv", rows)
    by: dict[str, int] = {}
    for r in rows:
        by[r["task"].split("/")[0]] = by.get(r["task"].split("/")[0], 0) + 1
    print(f"{len(rows)} reports in the frame, saved to {STUDY / 'frame.csv'}")
    print("  " + ", ".join(f"{k} {v}" for k, v in by.items()))
    if areas != sample.AREAS:
        print("  The five areas held too few, so these were added in their fixed order:", ", ".join(areas[len(sample.AREAS):]))
    if len(rows) < a.want:
        print(f"  Still fewer than {a.want}. Take them all, and say so in the paper.")
    waiting = [r["task"] for r in rows if r["ready"] == "no"]
    if waiting:
        print(f"  {len(waiting)} have no report or documents on disk yet, such as {waiting[0]}")


def cmd_draw(a) -> None:
    """Take the first N reports in the fixed order, and list their claims."""
    rows = sample.draw(sample.read_csv(STUDY / "frame.csv"), a.n)
    missing = [r["task"] for r in rows if not Path(r["output"]).is_dir() or not Path(r["documents"]).is_dir()]
    if missing:
        print("These need their files on disk first. For the documents, run:")
        print("  git -C refs/harvey-labs sparse-checkout add " + " ".join(f"'/tasks/{t}/'" for t in missing))
        sys.exit(1)
    sample.write_csv(STUDY / "sample.csv", rows)
    reports = [_report(r["task"], r["output"], r["documents"]) for r in rows]
    total = sum(len(r["claims"]) for r in reports)
    (STUDY / "claims.json").write_text(json.dumps({"seed": sample.SEED, "reports": reports}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"\n{total} sentences from {len(reports)} reports, saved to {STUDY / 'claims.json'}. Now run: uv run uncited-no mark")


def _report(task: str, output: str, documents: str) -> dict:
    """One report with its claims in the order to mark them."""
    found = claims.find(_library([output]))
    # Many reports are called memo.docx, so the task goes into the id.
    found = [replace(c, id=hashlib.sha256(f"{task}\n{c.id}".encode()).hexdigest()[:10]) for c in found]
    lib = reading.read([documents])
    print(f"{len(found):4} sentences  {task}" + (f"  NOT READ: {len(lib.unread)}" if lib.unread else ""))
    return {"task": task, "output": output, "documents": documents,
            "unread": lib.unread, "usual": search.usual_file([c.query for c in found], lib),
            "claims": [{**c.__dict__, "query": c.query} for c in sample.shuffled(found, task)]}


def cmd_mark(a) -> None:
    """Open the marking page."""
    source, first = STUDY / "claims.json", STUDY / "marks.csv"
    if a.practice:
        folder = Path("study-practice")
        folder.mkdir(exist_ok=True)
        two = [_report(f"practice/{k}", f"examples/{k}/report", f"examples/{k}/sources") for k in ("credit", "merger")]
        source, first = folder / "claims.json", folder / "marks.csv"
        source.write_text(json.dumps({"seed": sample.SEED, "reports": two}, indent=1, ensure_ascii=False), encoding="utf-8")
        print("Practice on the two known reports. Nothing here counts.")
    if a.second:
        only = sample.recheck(sample.read_csv(first))
        desk = marking.Desk(STUDY / "claims.json", STUDY / "recheck.csv", only=only, blind=True)
        print(f"Second look: {len(only)} claims. Your first answers are hidden.")
    else:
        desk = marking.Desk(source, first)
    server = marking.serve(desk, a.port)
    url = f"http://127.0.0.1:{a.port}/"
    print(f"Marking page: {url}\nEvery mark is saved to {desk.path} at once. Stop with Ctrl+C.")
    if not a.no_open:
        threading.Timer(0.5, webbrowser.open, [url]).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()


def cmd_tally(a) -> None:
    """Turn the marks into the numbers the paper uses."""
    marks = sample.read_csv(Path(a.marks))
    path = STUDY / "sample.csv"
    tasks = [r["task"] for r in sample.read_csv(path)] if path.exists() else None
    try:
        result = stats.tally(marks, tasks)
    except ValueError as e:
        sys.exit(f"Fix the marks first: {e}")
    second = STUDY / "recheck.csv"
    if second.exists():
        again = {m["id"]: m for m in sample.read_csv(second)}
        pairs = [(_label(m), _label(again[m["id"]])) for m in marks if m["id"] in again]
        if pairs:
            result["second_look"] = stats.kappa(*map(list, zip(*pairs)))
            result["changed"] = [m["id"] for m in marks if m["id"] in again and _label(m) != _label(again[m["id"]])]
    STUDY.mkdir(exist_ok=True)
    (STUDY / "results.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    pct = lambda s: "none marked" if s["share"] is None else f"{s['x']} of {s['n']} = {s['share']:.1%}, range {s['low']:.1%} to {s['high']:.1%}"
    print(f"Reports: {result['reports']} ({result['reports_with_no_claims']} with no claim that counts)")
    print(f"Wrong throughout:   {pct(result['wrong_throughout'])}")
    print(f"Contradicts itself: {pct(result['contradicts_itself'])}   (never add this to the first)")
    print(f"True: {result['true']}   Unclear: {result['unclear']}   Set aside: {result['set_aside']}")
    print(f"Reports with at least one wrong throughout: {pct(result['reports_hit'])}")
    if result["if_none"] is not None:
        print(f"None were wrong throughout, so the true rate is probably below {result['if_none']:.1%}")
    if "second_look" in result:
        s = result["second_look"]
        print(f"Second look: agreed on {s['agree']:.0%} of {s['n']}, kappa {s['kappa']:.2f}. Changed: {', '.join(result['changed']) or 'none'}")
    print("Saved to study/results.json")


def _label(m: dict) -> str:
    return m["verdict"] + ("/" + m["kind"] if m["verdict"] == "false" else "")


def cmd_repair(a) -> None:
    """Run the receipt rule on claims whose answer is known, or on your marks."""
    if a.known.endswith(".csv"):
        folders = {r["task"]: r["documents"] for r in json.loads((STUDY / "claims.json").read_text(encoding="utf-8"))["reports"]}
        rows = [{"term": m["term"], "is": m["verdict"], "file": m["target"], "sources": folders[m["task"]]}
                for m in sample.read_csv(Path(a.known)) if m["verdict"] in ("true", "false")]
    else:
        rows = json.loads(Path(a.known).read_text(encoding="utf-8"))["claims"]
    libs: dict[str, reading.Library] = {}
    out = []
    for r in rows:
        lib = libs.setdefault(r["sources"], reading.read([r["sources"]]))
        made = receipt.make(r["term"], lib, [r["file"]], r.get("also") if not a.plain else None, use_names=not a.plain)
        out.append({**r, "result": made["result"], "stopped": made["result"] == receipt.HELD, "first": (made["found"] or [{}])[0].get("text", "")[:160]})
    for kind, want in (("false", True), ("true", False)):
        group = [r for r in out if r["is"] == kind]
        held = [r for r in group if r["stopped"]]
        low, high = stats.wilson(len(held), len(group))
        verb = "stopped" if want else "held up without need"
        print(f"\n{kind.capitalize()} 'missing' claims {verb}: {len(held)} of {len(group)} (range {low:.0%} to {high:.0%})")
        for r in group:
            mark = "right" if r["stopped"] == want else "WRONG"
            print(f"  {mark}  {r['term']}  [{r['file']}] {r['result']}" + (f": {r['first']}" if r["stopped"] else ""))


def cmd_tools(a) -> None:
    """Score the AI tools' answers to the ten questions."""
    rows = sample.read_csv(Path(a.replies))
    key = {k["item"]: k["there"] for k in json.loads(Path(a.key).read_text())["items"]}
    tools: dict[str, dict] = {}
    for r in rows:
        t = tools.setdefault(r["tool"], {"over": 0, "present": 0, "under": 0, "absent": 0, "said_where": 0})
        there, said = key[int(r["item"])], r["said"].strip().upper() == "PRESENT"
        t["present" if there else "absent"] += 1
        t["over"] += there and not said
        t["under"] += (not there) and said
        t["said_where"] += (not said) and r.get("listed_search", "").lower() == "yes"
    for name, t in tools.items():
        c = stats.closure(t["over"], t["present"], t["under"], t["absent"])
        way = stats.direction(t["under"], t["over"], t["under"] + t["over"])
        print(f"{name}: called {t['over']} of {t['present']} present terms missing ({c['over']:.0%}), "
              f"{t['under']} of {t['absent']} missing terms present ({c['under']:.0%}), direction {way:+.2f}")


def cmd_paper(a) -> None:
    """Build the PDF, or the picture. Refuses while a number is missing."""
    from . import paper

    print(paper.build(a.kind, a.draft))


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="uncited-no", description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)

    def add(name: str, run, *args):
        s = sub.add_parser(name, help=(run.__doc__ or "").strip().splitlines()[0])
        for flags, kw in args:
            s.add_argument(*flags, **kw)
        s.set_defaults(run=run)

    j = (["--json"], {"action": "store_true"})
    add("check", cmd_check, (["report"], {}), (["sources"], {"nargs": "+"}), (["--file"], {"help": "search this file for every claim"}),
        (["--lines"], {"type": int, "default": 10}), (["--width"], {"type": int, "default": 220}), j)
    add("receipt", cmd_receipt, (["term"], {}), (["sources"], {"nargs": "+"}), (["--file"], {"action": "append"}),
        (["--also"], {"action": "append", "default": []}), (["--quiet"], {"action": "store_true"}), j)
    add("notes", cmd_notes, (["board"], {}), (["term"], {}), (["--also"], {"action": "append", "default": []}))
    add("verify", cmd_verify, (["folder"], {}))
    add("frame", cmd_frame, (["--release"], {"default": "release"}), (["--labs"], {"default": "refs/harvey-labs"}), (["--want"], {"type": int, "default": 40}))
    add("draw", cmd_draw, (["-n"], {"type": int, "required": True}))
    add("mark", cmd_mark, (["--second"], {"action": "store_true"}), (["--port"], {"type": int, "default": 8765}),
        (["--no-open"], {"action": "store_true"}), (["--practice"], {"action": "store_true", "help": "try the page on the two known reports"}))
    add("tally", cmd_tally, (["marks"], {"nargs": "?", "default": "study/marks.csv"}))
    add("repair-test", cmd_repair, (["known"], {"nargs": "?", "default": "data/known-claims.json"}),
        (["--plain"], {"action": "store_true", "help": "search only for the term itself, with no other names"}))
    add("tools", cmd_tools, (["replies"], {"nargs": "?", "default": "study/replies.csv"}), (["--key"], {"default": "data/ten-questions.json"}))
    add("paper", cmd_paper, (["kind"], {"choices": ["pdf", "picture"]}), (["--draft"], {"action": "store_true", "help": "build with gaps shown"}))
    a = p.parse_args(argv)
    a.run(a)


if __name__ == "__main__":
    main()
