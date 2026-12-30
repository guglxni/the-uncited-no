"""The marking page: a small local server that saves every mark to a CSV at once."""

from __future__ import annotations

import csv
import json
import os
from datetime import datetime, timezone
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib import resources
from pathlib import Path
from threading import Lock
from urllib.parse import parse_qs, urlparse

from . import reading, sample, search

FIELDS = ["id", "task", "term", "target", "verdict", "kind", "weight", "line", "place", "origin",
          "notes_had_it", "names", "note", "claim", "marked_at"]
CHOICES = {
    "verdict": {"true", "false", "unclear", "not_a_claim", "same_term"},
    "kind": {"", "throughout", "contradicts"},
    "weight": {"", "material", "minor"},
    "origin": {"", "misread", "copied", "unsourced", "unknown"},
    "notes_had_it": {"", "yes", "no"},
}
TERMS_PER_REPORT = 4


def check(mark: dict) -> str:
    """What is wrong with a mark, or an empty string."""
    if not mark.get("verdict"):
        return "Choose an answer first."
    for name, allowed in CHOICES.items():
        if mark.get(name, "") not in allowed:
            return f"{name} can't be {mark.get(name)!r}"
    if mark["verdict"] in ("true", "false", "unclear") and not mark.get("term", "").strip():
        return "Name the term first."
    if mark["verdict"] == "false":
        if not mark.get("kind"):
            return "Say whether the report is wrong throughout or contradicts itself."
        if not mark.get("weight"):
            return "Say whether it is material or minor."
        if not mark.get("line", "").strip():
            return "Copy the line that proves it wrong."
    return ""


class Desk:
    """The claims, the documents behind them and the marks so far."""

    def __init__(self, claims: Path, marks: Path, only: list[str] | None = None, blind: bool = False):
        self.data = json.loads(claims.read_text(encoding="utf-8"))
        self.path, self.lock, self.blind = marks, Lock(), blind
        self.claims = {c["id"]: {**c, "task": r["task"]} for r in self.data["reports"] for c in r["claims"]}
        self.only = [i for i in only if i in self.claims] if only is not None else None
        self.marks = {m["id"]: m for m in sample.read_csv(marks)} if marks.exists() else {}
        self.reports = {r["task"]: r for r in self.data["reports"]}

    @lru_cache(maxsize=6)
    def library(self, task: str, side: str) -> reading.Library:
        return reading.read([self.reports[task][side]])

    def terms(self, task: str) -> list[str]:
        return [m["term"] for m in self.marks.values() if m["task"] == task and m["verdict"] in ("true", "false", "unclear")]

    def queue(self) -> dict:
        if self.only is not None:
            rows = [{"task": "Second look", "terms": [], "full": False,
                     "claims": [{"id": i, "done": i in self.marks} for i in self.only]}]
        else:
            rows = []
            for task, r in self.reports.items():
                terms = self.terms(task)
                rows.append({"task": task, "terms": terms, "full": len(terms) >= TERMS_PER_REPORT,
                             "claims": [{"id": c["id"], "done": c["id"] in self.marks} for c in r["claims"]]})
        return {"reports": rows, "per_report": TERMS_PER_REPORT, "blind": self.blind}

    def claim(self, cid: str, file: str = "", also: str = "") -> dict:
        c = self.claims[cid]
        lib = self.library(c["task"], "documents")
        extra = [a.strip() for a in also.split(",") if a.strip()]
        b = search.beside(c["query"], lib, file, extra, usual=self.reports[c["task"]].get("usual", ""))
        own = [h for h in search.Search(self.library(c["task"], "output")).closest(c["query"], b["names"], 12)
               if not (h.passage.file == c["file"] and h.passage.n == c["passage"])]
        return {
            **c, "target": b["file"], "names": b["names"], "files": [f["file"] for f in lib.files], "unread": lib.unread,
            "closest": _rows(b["closest"]), "elsewhere": _rows(b["elsewhere"]), "in_report": _rows(own[:8]),
            "mark": self.marks.get(cid),
        }

    def find(self, task: str, side: str, file: str, q: str) -> list[dict]:
        lib = self.library(task, "output" if side == "report" else "documents")
        passages = [p for p in lib.passages if not file or p.file == file]
        exact = [search.Hit(p, 0, 0.0, q) for p in passages if search._has(q, p.text)][:15]
        near = search.Search(reading.Library(passages=passages)).closest(q, None, 15)
        seen = {(h.passage.file, h.passage.n) for h in exact}
        return _rows(exact + [h for h in near if (h.passage.file, h.passage.n) not in seen])

    def save(self, mark: dict) -> str:
        cid = mark.get("id", "")
        if cid not in self.claims:
            return "That claim isn't in this sample."
        c = self.claims[cid]
        row = {f: str(mark.get(f, "") or "").strip() for f in FIELDS}
        row.update(task=c["task"], claim=c["text"], marked_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
        row["target"] = row["target"] or search.target(c["query"], self.library(c["task"], "documents"), self.reports[c["task"]].get("usual", ""))
        problem = check(row)
        if problem:
            return problem
        same = [m for m in self.marks.values() if m["task"] == c["task"] and m["id"] != cid
                and m["verdict"] in ("true", "false", "unclear") and m["term"].lower() == row["term"].lower()]
        if self.only is None and same and row["verdict"] in ("true", "false", "unclear"):
            return "That term is already marked for this report. Use 'Same term again'."
        with self.lock:
            self.marks[cid] = row
            self.path.parent.mkdir(parents=True, exist_ok=True)
            new = self.path.with_suffix(".tmp")
            with new.open("w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=FIELDS)
                w.writeheader()
                w.writerows(self.marks.values())
            os.replace(new, self.path)
        return ""


def _rows(hits: list) -> list[dict]:
    return [{"file": h.passage.file, "n": h.passage.n, "under": h.passage.where, "text": h.passage.text} for h in hits]


def serve(desk: Desk, port: int = 8765) -> ThreadingHTTPServer:
    page = (resources.files("uncited_no") / "marking.html").read_bytes()
    hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args) -> None:
            pass

        def _send(self, body: bytes, kind: str = "application/json", status: int = 200) -> None:
            self.send_response(status)
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _json(self, value, status: int = 200) -> None:
            self._send(json.dumps(value).encode(), status=status)

        def do_GET(self) -> None:
            if self.headers.get("Host") not in hosts:
                return self._json({"problem": "wrong host"}, 403)
            url = urlparse(self.path)
            q = {k: v[0] for k, v in parse_qs(url.query).items()}
            try:
                if url.path == "/":
                    return self._send(page, "text/html")
                if url.path == "/api/queue":
                    return self._json(desk.queue())
                if url.path == "/api/claim":
                    data = desk.claim(q["id"], q.get("file", ""), q.get("also", ""))
                    return self._json(data)
                if url.path == "/api/find":
                    return self._json(desk.find(q["task"], q.get("side", ""), q.get("file", ""), q["q"]))
            except KeyError as e:
                return self._json({"problem": f"unknown {e}"}, 404)
            self._json({"problem": "not here"}, 404)

        def do_POST(self) -> None:
            if self.headers.get("Host") not in hosts or self.headers.get("Content-Type") != "application/json":
                return self._json({"problem": "wrong host or type"}, 403)
            if self.path != "/api/mark":
                return self._json({"problem": "not here"}, 404)
            try:
                mark = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 200_000)))
            except ValueError:
                return self._json({"problem": "not JSON"}, 400)
            problem = desk.save(mark)
            self._json({"problem": problem} if problem else {"saved": True}, 400 if problem else 200)

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)
