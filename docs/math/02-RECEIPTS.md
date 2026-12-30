# Receipts

When a report may say that something wasn't found. Code: `src/uncited_no/receipt.py`. Tests: `tests/test_search.py`, and `uv run uncited-no repair-test`.

## The rule

**No "missing" without a search receipt.** The receipt has four parts.

| Part | Holds |
|---|---|
| `asked` | The term, and the files the question is about |
| `read` | Each file that was read, with its size in lines and its SHA-256, and each file that wasn't, with the reason |
| `searched` | Every name that was searched |
| `closest` and `found` | The closest lines, and every line that uses one of the names |

Then one of three results:

```
found something under one of the names            ->  held
found nothing, everything read, 2+ names tried    ->  not found
found nothing, but a file or a second name lacks  ->  not found in the parts read
```

**The word "missing" never appears.** `say` gives the only sentence a report may use. "Not found under these names" is a fact about the search. "Missing" is a judgement about the contract, and a person makes it.

## Why coverage is the point

Take a question with a scope `S(q)`, here "anywhere in the draft agreement". The evidence covers a scope `S(E)`, here the files that were read.

```
complete = 1   only if the evidence shows full coverage and S(q) lies inside S(E)
may say no     only if complete = 1
```

That is the definition in ["When Absence Is Evidence"](https://arxiv.org/abs/2608.04591). Finding nothing in half a contract tells you about that half.

Two ways to go wrong, each with its own rate:

| Name in the paper | Meaning | Formula |
|---|---|---|
| Over-closure | Says "no" when the evidence doesn't cover the question | P(says no, given unknown) |
| Under-closure | Says "unknown" when the evidence does cover it | P(says unknown, given a proper no) |

In that paper, plain prompting made all three models over-close more than they under-closed: 37% against 22%, 41% against 12%, and 76% against 1%. So models tend to say "no" too soon. Asking for a certificate with three fields helped, and most of the errors left were in the field about coverage.

**We don't ask a model for that field.** We compute it: which files opened, how many names were tried. A model can't talk itself past it.

## Worked example

Term: "judgment currency", in the draft credit agreement.

- Asked: 1 file. Read: 1 file, 1,386 lines. Not read: none.
- Searched: "judgment currency", "currency indemnity".
- Found: nothing.
- Result: **not found**. It says: `'judgment currency' was not found in draft-credit-agreement.docx. Searched for: 'judgment currency', 'currency indemnity'. All of it was read.`

Term: "interest rate floor", same file.

- Searched: also "SOFR floor", "benchmark floor", "interest floor", "Floor".
- Found: 12 lines, the definition among them. Three are postal addresses, such as "34th Floor".
- Result: **held**. It says: `Do not say 'interest rate floor' is missing. 12 line(s) in draft-credit-agreement.docx use its name. Read them first.`

The addresses show the price of a short name: some noise, which costs a reader a few seconds. A missed floor costs more.

## Testing the rule

Two numbers, never one:

```
stopped = false "missing" claims held     / all false "missing" claims      (want this high)
held up = true "missing" claims held      / all true "missing" claims       (want this low)
```

| Test | Stopped | Held up without need |
|---|---|---|
| Known cases, with the list of names | 5 of 5 (57% to 100%) | 0 of 20 (0% to 16%) |
| Known cases, with the term alone | 4 of 5 (38% to 96%) | 0 of 20 |

With the term alone, "financial viability" gets through, because the paragraph says "financial resources". That is why one name is never enough for a full "not found".

**This test is easy on purpose, and the paper says so.** We knew the five cases when we wrote the names, and we picked the 20 absent terms. It shows that the code does what the rule says. The fair test is the sample:

```bash
uv run uncited-no repair-test study/marks.csv
```

Run it with `data/names.json` as it stood when the rules were pushed. Names you add while marking come after.

## Scoring the AI tools

The same two rates, for ten questions with five terms present and five absent:

```
over  = present terms called missing / present terms
under = missing terms called present / missing terms
```

Never average them into one accuracy. A tool that says "present" to everything scores 50% and so does one that says "not present" to everything, and they fail in opposite ways.

## Where it comes from

| Part | Source | Status |
|---|---|---|
| Three fields: what was asked, what was read, does it cover | [2608.04591](https://arxiv.org/abs/2608.04591), its certificate prompt | Adapted. There a model fills them in. Here code does |
| Complete only if the question's scope lies inside the evidence's scope | Same paper, its task definition | Taken as the idea. We can check files and names, not meaning |
| Over and under as two rates | Same paper, its metrics | Taken for the test of AI tools. A "missing" about a term that is there stands in for over-closure |
| A reason with every "no" | [OpenVEX](https://github.com/openvex/spec/blob/main/OPENVEX-SPEC.md): a `not_affected` statement must carry a justification or an impact statement | Adapted from software security |
| Held as soon as a name appears, "not found in the parts read", the sentence itself | | Ours |

## What isn't claimed

- That "not found" means absent. A clause can use none of our names. On CUAD the search misses about one marked clause in six ([01-SEARCH](01-SEARCH.md)).
- That the paper tested contracts. It used made-up records, conference proceedings and drug labels.
