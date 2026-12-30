"""Turn files into passages that can be searched and pointed at.

Nothing is skipped in silence. A file that can't be read is returned in
`unread`, because "not found" only means something if you know what was read.
"""

from __future__ import annotations

import csv
import hashlib
import re
import zipfile
from dataclasses import dataclass, field
from email import policy
from email.parser import BytesParser
from pathlib import Path

from lxml import etree

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
HEADING = re.compile(r"^\s*((?:Section|Article|Clause|Schedule|Exhibit|Annex|Part)\s+[\w.()\-]+|§\s*[\d.]+)", re.I)
READS = {".docx", ".xlsx", ".pptx", ".eml", ".txt", ".md", ".csv"}


@dataclass(frozen=True)
class Passage:
    file: str
    n: int
    text: str
    where: str = ""

    def place(self) -> str:
        return f"{self.file}, passage {self.n}" + (f" (under {self.where})" if self.where else "")


@dataclass
class Library:
    passages: list[Passage] = field(default_factory=list)
    files: list[dict] = field(default_factory=list)
    unread: list[dict] = field(default_factory=list)

    def of(self, name: str) -> list[Passage]:
        return [p for p in self.passages if p.file == name]


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("\u00a0", " ")).strip()


def _parser() -> etree.XMLParser:
    return etree.XMLParser(resolve_entities=False, no_network=True, huge_tree=True)


def _paragraph(p) -> str:
    """All text of one Word paragraph, tracked changes included.

    python-docx leaves out text inside a tracked insertion. In a redline that
    would make a clause look missing when it is there. Deleted text is kept
    and marked, so nobody mistakes it for live text.
    """
    out: list[str] = []
    for el in p.iter():
        nearest = next((a for a in el.iterancestors(f"{W}p")), None)
        if nearest is not p:
            continue
        if el.tag == f"{W}t":
            out.append(el.text or "")
        elif el.tag == f"{W}delText" and el.text:
            out.append(f"[deleted: {el.text}]")
        elif el.tag in (f"{W}tab", f"{W}br", f"{W}cr"):
            out.append(" ")
    return _clean("".join(out)).replace("][deleted: ", "")


def _inside(el, tag: str) -> bool:
    return next(el.iterancestors(tag), None) is not None


def _docx(path: Path) -> list[str]:
    parts = re.compile(r"word/(document|header\d*|footer\d*|footnotes|endnotes|comments)\.xml$")
    lines: list[str] = []
    with zipfile.ZipFile(path) as z:
        names = sorted((n for n in z.namelist() if parts.match(n)), key=lambda n: ("document" not in n, n))
        if not names:
            raise ValueError("no Word text inside")
        for name in names:
            root = etree.fromstring(z.read(name), _parser())
            for el in root.iter(f"{W}p", f"{W}tr"):
                if el.tag == f"{W}tr":
                    if _inside(el, f"{W}tr"):
                        continue
                    cells = [" ".join(filter(None, (_paragraph(p) for p in c.iter(f"{W}p")))) for c in el.iter(f"{W}tc")]
                    lines.append(" | ".join(filter(None, cells)))
                elif not _inside(el, f"{W}tr"):
                    lines.append(_paragraph(el))
    return lines


def _xlsx(path: Path) -> list[str]:
    import openpyxl

    book = openpyxl.load_workbook(path, data_only=True, read_only=False)
    lines = []
    for sheet in book.worksheets:
        for row in sheet.iter_rows():
            cells = [_clean(str(c.value)) for c in row if c.value is not None]
            cells += [f"[comment: {_clean(c.comment.text)}]" for c in row if c.comment]
            if cells:
                lines.append(f"{sheet.title}: " + " | ".join(cells))
    return lines


def _pptx(path: Path) -> list[str]:
    lines = []
    with zipfile.ZipFile(path) as z:
        slides = [n for n in z.namelist() if re.match(r"ppt/(slides|notesSlides)/\w+\.xml$", n)]
        for name in sorted(slides, key=lambda n: (len(n), n)):
            root = etree.fromstring(z.read(name), _parser())
            for p in root.iter(f"{A}p"):
                lines.append("".join(t.text or "" for t in p.iter(f"{A}t")))
    return lines


def _eml(path: Path) -> list[str]:
    mail = BytesParser(policy=policy.default).parsebytes(path.read_bytes())
    lines = [f"{h}: {mail[h]}" for h in ("From", "To", "Cc", "Date", "Subject") if mail[h]]
    body = mail.get_body(preferencelist=("plain", "html"))
    if body is not None:
        text = body.get_content()
        if body.get_content_type() == "text/html":
            text = re.sub(r"<(br|/p|/div|/tr)[^>]*>", "\n", text, flags=re.I)
            text = re.sub(r"<[^>]+>", " ", text)
        lines += re.split(r"\n\s*\n", text)
    names = [a.get_filename() or "unnamed" for a in mail.iter_attachments()]
    if names:
        lines.append("[attachments not read: " + ", ".join(names) + "]")
    return lines


def _text(path: Path) -> list[str]:
    raw = path.read_text(encoding="utf-8", errors="replace")
    if path.suffix.lower() == ".csv":
        return [" | ".join(filter(None, map(str.strip, row))) for row in csv.reader(raw.splitlines())]
    return raw.splitlines() if path.suffix.lower() == ".md" else re.split(r"\n\s*\n|\r\n", raw)


_READERS = {".docx": _docx, ".xlsx": _xlsx, ".pptx": _pptx, ".eml": _eml, ".txt": _text, ".md": _text, ".csv": _text}


def read(paths: list[str | Path], shortest: int = 3) -> Library:
    """Read files, or every file in a folder, into one library."""
    lib = Library()
    files: list[Path] = []
    for p in map(Path, paths):
        files += sorted(f for f in p.rglob("*") if f.is_file() and not f.name.startswith((".", "~$"))) if p.is_dir() else [p]
    for path in files:
        reader = _READERS.get(path.suffix.lower())
        if reader is None:
            lib.unread.append({"file": path.name, "why": f"{path.suffix or 'this'} files can't be read by this tool"})
            continue
        try:
            lines = reader(path)
        except Exception as error:  # a broken file must show up, not vanish
            lib.unread.append({"file": path.name, "why": f"{type(error).__name__}: {error}"})
            continue
        where, n = "", 0
        for line in lines:
            line = _clean(line)
            if len(line) < shortest:
                continue
            n += 1
            head = HEADING.match(line)
            if head and len(line) < 160:
                where = line[:90]
            lib.passages.append(Passage(path.name, n, line, where))
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        lib.files.append({"file": path.name, "passages": n, "sha256": digest})
        if n == 0:
            lib.unread.append({"file": path.name, "why": "opened, but no text found (a scan?)"})
    return lib
