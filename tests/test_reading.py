import hashlib
import zipfile

import docx
import openpyxl

from uncited_no import claims, reading

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


def word(path, body, extra=None):
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("word/document.xml", f"<w:document {W}><w:body>{body}</w:body></w:document>")
        for name, xml in (extra or {}).items():
            z.writestr(name, xml)


def test_a_tracked_insertion_is_read(tmp_path):
    """python-docx leaves this text out, which would make the clause look missing."""
    f = tmp_path / "redline.docx"
    word(f, '<w:p><w:r><w:t>The Floor is </w:t></w:r><w:ins w:id="1" w:author="A"><w:r><w:t>0.50% per annum</w:t></w:r></w:ins>'
            '<w:del w:id="2" w:author="A"><w:r><w:delText>0.25%</w:delText></w:r></w:del></w:p>')
    assert reading.read([f]).passages[0].text == "The Floor is 0.50% per annum[deleted: 0.25%]"


def test_python_docx_really_does_leave_it_out(tmp_path):
    f = tmp_path / "a.docx"
    d = docx.Document()
    p = d.add_paragraph("The Floor is ")
    from docx.oxml import parse_xml
    p._p.append(parse_xml(f'<w:ins {W} w:id="1" w:author="A"><w:r><w:t>0.50%</w:t></w:r></w:ins>'))
    d.save(f)
    assert "0.50%" not in docx.Document(f).paragraphs[0].text
    assert "0.50%" in reading.read([f]).passages[0].text


def test_a_table_row_stays_together_and_nothing_is_read_twice(tmp_path):
    f = tmp_path / "t.docx"
    d = docx.Document()
    d.add_paragraph("Section 2.05 Interest")
    t = d.add_table(1, 2)
    t.cell(0, 0).text, t.cell(0, 1).text = "TLB floor", "0.50%"
    d.save(f)
    lib = reading.read([f])
    assert [p.text for p in lib.passages] == ["Section 2.05 Interest", "TLB floor | 0.50%"]
    assert lib.passages[1].where == "Section 2.05 Interest"


def test_footnotes_and_headers_are_read(tmp_path):
    f = tmp_path / "n.docx"
    word(f, "<w:p><w:r><w:t>Body text</w:t></w:r></w:p>",
         {"word/footnotes.xml": f"<w:footnotes {W}><w:footnote><w:p><w:r><w:t>The floor is 0.50%</w:t></w:r></w:p></w:footnote></w:footnotes>"})
    assert "The floor is 0.50%" in [p.text for p in reading.read([f]).passages]


def test_sheets_mail_and_text(tmp_path):
    book = openpyxl.Workbook()
    book.active.append(["Floor", 0.005])
    book.save(tmp_path / "s.xlsx")
    (tmp_path / "m.eml").write_text("From: a@example.com\nSubject: No flex\n\nThe floor stays.\n\nBye")
    (tmp_path / "n.txt").write_text("First part.\n\nSecond part.")
    lib = reading.read([tmp_path])
    text = " ".join(p.text for p in lib.passages)
    assert "Sheet: Floor | 0.005" in text and "Subject: No flex" in text and "Second part." in text
    assert len(lib.files) == 3 and not lib.unread


def test_what_cannot_be_read_is_listed(tmp_path):
    (tmp_path / "scan.pdf").write_bytes(b"%PDF")
    (tmp_path / "broken.docx").write_bytes(b"not a zip")
    (tmp_path / "empty.txt").write_text("")
    assert {u["file"] for u in reading.read([tmp_path]).unread} == {"scan.pdf", "broken.docx", "empty.txt"}


def test_sentences_do_not_break_at_a_case_number():
    s = claims.sentences("Under Case No. 5 and M. 9876 the draft is silent. It omits the floor.")
    assert s == ["Under Case No. 5 and M. 9876 the draft is silent.", "It omits the floor."]


def test_claim_words():
    for text in ("The draft omits X.", "The criteria are silent on X.", "The draft fails to explicitly define X.",
                 "There is no express provision for X.", "X: Not specified", "The agreement does not contain X."):
        assert claims.SAYS_MISSING.search(text), text
    for text in ("The floor is 0.50%.", "The period was cut from 15 to 10 days."):
        assert not claims.SAYS_MISSING.search(text), text


def test_slides_are_read_with_their_notes(tmp_path):
    a = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
    with zipfile.ZipFile(tmp_path / "deck.pptx", "w") as z:
        z.writestr("ppt/slides/slide1.xml", f"<s {a}><a:p><a:r><a:t>The cap is </a:t></a:r><a:r><a:t>$2 million.</a:t></a:r></a:p></s>")
        z.writestr("ppt/notesSlides/notesSlide1.xml", f"<s {a}><a:p><a:r><a:t>Ask about the cap.</a:t></a:r></a:p></s>")
    text = [p.text for p in reading.read([tmp_path]).passages]
    assert text == ["The cap is $2 million.", "Ask about the cap."]


def test_each_file_has_its_checksum(tmp_path):
    (tmp_path / "n.txt").write_text("One line.")
    assert reading.read([tmp_path]).files[0]["sha256"] == hashlib.sha256(b"One line.").hexdigest()
