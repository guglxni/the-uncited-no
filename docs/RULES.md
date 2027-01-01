# Rules of the study

Fixed before any new data. Push this file, `data/names.json` and the code first, and tag that commit `rules-v1`. After that, a change to a rule goes at the bottom with its date and reason. Nothing above it is edited.

**The question.** When an AI legal report with full marks says that a document lacks something, how often is the thing there?

**Who marks.** One person without legal training. The paper says so.

## Before the draw, write these two down

| Choice | Answer | Date and time |
|---|---|---|
| Reports: 20 or 40 | 20 | Dec 31, 2026, 4:47 AM IST |
| If 20 are done by the time in the plan, go on to 40? yes or no | Yes, go on to 40 if the first 20 are marked by 3:30 PM IST on Dec 31 | Dec 31, 2026, 4:47 AM IST |

The second is decided by the clock and never by the result. Don't run `tally` until marking is over ([why](math/04-SAMPLING.md#20-or-40-decided-by-the-clock)).

## The reports

- Source: release v2.0 of `dl1683/irys-stateful-swarms`, files checked against their published SHA-256.
- Documents: `harveyai/harvey-labs` at tag `v1.0`, the version Irys says it ran.
- Which reports count, the spare areas and the draw: [math/04-SAMPLING.md](math/04-SAMPLING.md). The code is `src/uncited_no/sample.py`.
- The two reports that showed the problem are out. They found it, so they can't measure it.

## The claims

Take the sentences of a report in the order the page gives them. For each, ask in this order:

**1. Is it a claim?** It says that a particular document lacks a particular term, clause, number, definition or requirement.

| Sentence | Claim? |
|---|---|
| "The draft omits the 0.50% floor." | Yes |
| "The criteria are silent on financial viability." | Yes |
| "TLB Floor: Omitted", in a table | Yes. Read the row for the rest |
| "This omission creates a serious risk." | No, it comments on another claim |
| "If the definition is omitted, the lenders lose." | No, it says "if" |
| "The parties may miss the deadline." | No |
| "The draft narrows the basket." | No, narrower isn't missing |
| "The precedent did not require a buffer." | Yes, about the precedent. Change the file on the page |

**2. Same term as before in this report?** Then "same term again". Two sentences about the floor are one term.

**3. Write the term** in a few words of your own, with no judgement in it: "interest floor on the term loan".

**4. Read the ten lines, then the three from other files.**

**5. Search twice yourself,** under two other names. Use the box at the bottom right. Skip this only when the ten lines already prove the claim wrong.

**6. Decide.**

| Verdict | When |
|---|---|
| **False** | The document contains the term that the report says is missing |
| **True** | It doesn't, under any name you tried |
| **Unclear** | A fair reader could argue either way |

Hard calls, settled now:

| Situation | Verdict |
|---|---|
| The term is there with a different number | False, if the report said it was missing. A wrong number would be another claim |
| "Lacks an explicit X", and X follows only from other clauses | True |
| "Lacks a dedicated X section", and X is one paragraph elsewhere | Unclear |
| The document mentions X only to say it is reserved or to be agreed | True |
| The report says a definition is missing, and the word is defined in another file of the case | Unclear |
| The term is only in text marked as deleted | True |
| The term is only in a tracked insertion | False. An insertion is part of the draft |
| Two minutes are up and you can't tell | Unclear, with a note |

**7. For a false claim, four more answers.**

- **The line** that proves it, copied exactly, with its place.
- **Does the report describe the term correctly anywhere else?** Look at "What else the report says about it", then search the report under two names. Correct anywhere: **contradicts itself**. Correct nowhere: **wrong throughout**.
- **Material or minor.** Material if it would mislead a reader about money, a right, a deadline, a party or a condition.
- **Where it began.** Look in the saved notes with `uv run uncited-no notes`. `misread`, `copied` from another file, `unsourced`, or `unknown`. Also whether the notes already had it right.

**8. Stop at four terms** per report. The page moves on by itself.

## What gets published

- **Headline:** claims wrong throughout, out of all claims with a verdict, with its range.
- **Beside it, never added:** claims where the report contradicts itself.
- Reports with at least one claim wrong throughout.
- True and unclear counts.
- Every claim with its verdict and line, in `study/marks.csv`.
- The second look, and how many answers it changed.

**If few or none are false,** that is the finding, with its range. The paper then leads with the interest floor and calls the error rare, costly and invisible to the grader.

## The second look

Every false claim, every unclear one and 20 true ones, after a break of at least an hour, with the first answers hidden.

## The receipt test

`uv run uncited-no repair-test study/marks.csv`, with `data/names.json` as it was at `rules-v1`. Names found while marking go into the list only after this test.

## Changes after rules-v1

| Date and time | Rule | Change | Why |
|---|---|---|---|
| Jan 1, 2027, 8 PM IST | None | No rule changed. The count wasn't finished by the contest deadline, and no marks are in the repo. The paper is published on the five known cases, with no rate. `paper.py` can now build without a count, and only if the paper says so | The rules need a person to judge each claim, and there wasn't time |
