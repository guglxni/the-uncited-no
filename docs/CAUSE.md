# Where the error comes from

Everything here is at commit `df49048` of [irys-stateful-swarms](https://github.com/dl1683/irys-stateful-swarms/tree/df4904836f9132288ecc110192798d59ab00f943), the newest on Dec 31, 2026. The run being studied is release v2.0, from August. **So the code shows how it can happen. The saved notes show how it did.**

## In the code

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
| 1. Floor | e78, e403, e27 | e280, e155, e550, then e856 from an analysis step | **Readers missed it.** Lines 125 and 133 played no part. Don't say they did |
| 2. Equity cure | e340, e341, e342 | e346, e476, e867, then e812, **with no source** | Readers missed it, then the way in from 1 repeated it |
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

1. **A gap needs a receipt.** Before a "gap" note is saved, search the documents for the term under two names or more. If a name is found, hold the note and point at the line.
2. **Two types.** `absent` for "searched, not found", `unknown` for "couldn't tell". Only `absent`, with its receipt, may reach the report as "not found".
3. **Look at your own notes first.** In all five cases the right line was already saved. Compare a new gap with them by name.

Step 3 needs no new search and would have caught all five here.
