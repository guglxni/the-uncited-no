# Where the error comes from

Everything here is at commit `df49048` of [irys-stateful-swarms](https://github.com/dl1683/irys-stateful-swarms/tree/df4904836f9132288ecc110192798d59ab00f943), the newest until the morning of Dec 31, 2026. At `73f4ede`, tested next, lines 125 and 133 are unchanged. Irys then replaced the whole engine: see [The newest version](#the-newest-version). The run being studied is release v2.0, from August. **So the code shows how it can happen. The saved notes show how it did.**

## Going back to check fails

**This is the main cause, found on Dec 31 after `rules-v1`. No rule changed.** The first readers got all five terms right. Every note in the credit run that wrongly calls one of its three terms missing was written later, from round 3 on, when a worker went back to look.

Irys's own section lookup can't hand that worker the right text. Run it on the example files, with no model and no key:

```bash
uv run python scripts/lookup_test.py refs/irys-stateful-swarms
```

| Ask for | You get |
|---|---|
| "Section 1.01", "Section 2.05" or "Section 2.15" of the credit agreement | One line of the contents page, 104 characters |
| "Article II", or the full document | The first 24,000 characters, which end at the letter B of the definitions |
| Anything in the merger proposal | The first 24,000 characters, which end 27 characters before paragraph 16(c) |

**No request can return any of the five terms.** The lookup starts at the top of the file or at a heading it knows, and stops after 24,000 characters. No start lies close enough.

**Why it doesn't know the headings.** The reader turns the Word file into text where real headings are bold: `**[Section 1.01 --- Defined Terms]{.underline}**`. The index looks for lines that begin with "Section". Only the contents page has those.

**It was still so at `73f4ede`.** There, a better lookup by another entrant had been merged. It now says when a text was cut, but "Section 1.01" still returns the one line, with no warning. Reading bold lines as headings brings back the floor (through 2.05), the cure right and the Most Favored Nation clause. We tried that on a copy.

**A sign that this is what the workers saw.** Note e155 says that "Adjusted Term SOFR" mentions "the Floor", which is never defined. The first 24,000 characters hold the first definition and stop long before the second.

### The newest version

On Dec 31 Irys replaced the engine that wrote these reports, and `src/swarm/` is gone. At `101fb30`, the newest commit on Jan 1, 2027, we ran the same test:

- **The lookup is kept,** in `src/section_index.py`, and "Section 1.01" still returns the one line of the contents page.
- **It has another job now.** Files are read whole, in pieces. The lookup fetches the source text when a claim is checked (`_cited_text` in `src/loop/actions.py`).
- **We haven't run the new engine.** So we don't know whether its reports make this mistake.

**What we can't show.** The run doesn't save the text each worker was given. So the lookup is tested, and its part in each note is inferred. For cases 4 and 5 the spreadsheet is where the mistake began, and the lookup is why a second look couldn't catch it.

**Credit.** [Kasauti](https://github.com/vj-io/kasauti-ai) first showed that this index takes contents lines for sections, and what the first reading then makes up. [halfread](https://github.com/AdityaKuranjekar/halfread) first showed that the lookup returns the wrong text without a warning, and fixed part of it. Ours is the link to wrong "missing" claims in a finished report with full marks.

## In the rest of the code

| # | What | Where |
|---|---|---|
| 1 | A late note without a source is dropped, **unless its type is "gap"** | `src/swarm/state_conversion.py`, lines 125 and 133, and again at 210 and 217 |
| 2 | Workers are told: "If you cannot determine something, return type "gap"" | `src/swarm/worker_dispatch.py`, line 212 |
| 3 | A filter stops empty notes such as "there is no...", but only for one type, observations | `src/swarm/worker_dispatch.py`, `passes_quality_gate`, lines 338 to 354 |
| 4 | The writer is told twice not to state gaps as facts | `src/swarm/synthesis.py`, lines 1626 and 1642 |
| 5 | Nothing compares a "gap" with the notes that already hold the term, or checks that the writer obeyed | No such step was found in `src/swarm/` |

Line 1 in the code itself:

```python
if entry_type != "gap" and not valid_sources:
    dropped += 1
    continue
```

**Two meanings in one word.** "Gap" stands for "the document lacks this" and for "I couldn't tell". By the time the writer sees it, the two look the same.

**Be fair about 4.** The team saw the danger and wrote a rule for it. A sentence in a prompt isn't a check.

## In the saved notes

| Case | Notes that had it right | Notes that said missing | So |
|---|---|---|---|
| 1. Floor | e78, e403, e27 | e280, e155, e550, then e856 from an analysis step | **A second look missed it.** Lines 125 and 133 played no part. Don't say they did |
| 2. Equity cure | e340, e341, e342 | e346, e476, e867, then e812, **with no source** | A second look missed it, then the way in from 1 repeated it |
| 3. Most Favored Nation | e623, e624, e625 | e845, e475, e868, then e810, **with no source** | The same |
| 4. Financial resources | e6501 | e3131, e21490, e25338 | A spreadsheet in the folder said it, wrongly |
| 5. Independence | e6500 | e3133 | The same spreadsheet |

e810 and e812 were written by `state_conversion_reviewer`, the step in line 1 of the code table.

See them: `uv run uncited-no notes examples/credit/notes.json "equity cure"`. Our `notes.json` is cut down to these five terms. The full ones are in the Irys repo, under `examples/`.

| Gap notes in the full files | All | With no source |
|---|---|---|
| Credit agreement | 135 of 2,400 notes | 15 |
| Merger remedies | 54 of 582 notes | 8 |

No observation in either run lacks a source: 0 of 2,044 and 0 of 316. The rule works for a "yes". It was never asked of a "no".

## In the grading

| What | Where |
|---|---|
| The judge's prompt holds the task, the report, the title of the point and what to look for. No source document | `evaluation/prompts/rubric_criterion.txt`, [harvey-labs v1.0](https://github.com/harveyai/harvey-labs/tree/v1.0) |
| "the LLM judge reads only the relevant output files" | `docs/eval-strategies.md`, same version |
| Of the 40 points in the credit task, one is about a floor, the revolving loan's | `examples/credit/scores.json` |
| C-009 (equity cure) and C-013 (Most Favored Nation) pass on the correct passages | Same file |
| The example runs were graded by `gemini-3.1-flash-lite` | Same file, `judge_model` |

This isn't a fault in Harvey's benchmark. It measures whether a report finds what it should. It was never built to catch what a report adds.

## The repair to suggest

Smallest first. Suggest it, don't push it.

0. **Read bold lines as headings,** so that asking for a section returns the section.
1. **A gap needs a receipt.** Before a "gap" note is saved, search the documents for the term under two names or more. If a name is found, hold the note and point at the line.
2. **Two types.** `absent` for "searched, not found", `unknown` for "couldn't tell". Only `absent`, with its receipt, may reach the report as "not found".
3. **Look at your own notes first.** In all five cases the right line was already saved. Compare a new gap with them by name.

Step 3 needs no new search and would have caught all five here.
