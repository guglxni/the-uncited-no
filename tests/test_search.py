import math

from uncited_no import receipt, search
from uncited_no.reading import Library, Passage

LINES = ["The floor is 0.50% for term loans", "The margin is 4.25% for term loans", "The borrower pays the agency fee"]


def lib(lines, name="draft.docx", unread=()):
    return Library([Passage(name, i, t) for i, t in enumerate(lines, 1)], [{"file": name, "passages": len(lines), "sha256": "x"}], list(unread))


def by_hand(query, lines, k1=1.5, b=0.75):
    docs = [search.words(t) for t in lines]
    mean = sum(map(len, docs)) / len(docs)
    out = []
    for d in docs:
        s = 0.0
        for q in search.words(query):
            n = sum(q in x for x in docs)
            tf = d.count(q)
            if n and tf:
                s += math.log(1 + (len(docs) - n + 0.5) / (n + 0.5)) * tf / (tf + k1 * (1 - b + b * len(d) / mean))
        out.append(s)
    return out


def test_scores_match_the_formula_in_the_maths_file():
    got = dict(search.Search(lib(LINES)).once("the draft omits the floor on term loans"))
    want = by_hand("the draft omits the floor on term loans", LINES)
    for i, w in enumerate(want):
        assert abs(got.get(i, 0.0) - w) < 1e-6
    assert [round(w, 4) for w in want] == [0.7683, 0.376, 0.0]


def test_fused_order_is_the_sum_of_the_ranks():
    s = search.Search(lib(LINES))
    hits = s.closest("term loans", ["floor"])
    assert hits[0].passage.n == 1
    ranks = [dict((i, r) for r, (i, _) in enumerate(s.once(q), 1)).get(0) for q in ("term loans", "floor")]
    assert abs(hits[0].score - sum(1 / (60 + r) for r in ranks)) < 1e-12


def test_unknown_words_and_empty_files():
    assert search.Search(lib(LINES)).closest("zzz qqq") == []
    assert search.Search(Library()).closest("floor") == []


def test_the_subject_picks_the_file():
    two = Library([Passage("draft-agreement.docx", 1, "a b"), Passage("term-sheet.docx", 1, "a b")],
                  [{"file": "draft-agreement.docx", "passages": 1}, {"file": "term-sheet.docx", "passages": 1}])
    assert search.target("The draft omits the cure rights agreed in the Term Sheet.", two) == "draft-agreement.docx"
    assert search.target("The Term Sheet is silent on the draft's cap.", two) == "term-sheet.docx"


def test_receipt_holds_a_term_that_is_there():
    r = receipt.make("interest rate floor", lib(LINES))
    assert r["result"] == receipt.HELD and not receipt.allowed(r)
    assert r["found"][0]["passage"] == 1 and "Do not say" in r["say"]


def test_receipt_allows_only_what_was_looked_for():
    r = receipt.make("judgment currency", lib(LINES))
    assert r["result"] == receipt.NOT_FOUND and r["covers_question"]
    one = receipt.make("sunset clause", lib(LINES))
    assert one["result"] == receipt.PARTLY and "Only one name" in one["say"]
    broken = receipt.make("judgment currency", lib(LINES, unread=[{"file": "annex.pdf", "why": "scan"}]))
    assert broken["result"] == receipt.PARTLY and "annex.pdf" in broken["say"]
    assert not receipt.allowed(None)


def test_receipt_never_says_missing():
    for term in ("judgment currency", "sunset clause"):
        assert "missing" not in receipt.make(term, lib(LINES))["say"]


def test_lines_from_the_other_files_come_along():
    two = Library([Passage("contract.docx", 1, "Rent is due monthly."), Passage("sheet.xlsx", 4, "The floor is missing from the contract.")],
                  [{"file": "contract.docx", "passages": 1}, {"file": "sheet.xlsx", "passages": 1}])
    b = search.beside("The contract omits the floor.", two)
    assert b["file"] == "contract.docx" and [h.passage.n for h in b["elsewhere"]] == [4]
