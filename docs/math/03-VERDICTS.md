# Verdicts

What counts as what, and why two kinds of error are never added. Code: `check()` in `src/uncited_no/marking.py`, `tally()` in `src/uncited_no/stats.py`. Test: `tests/test_study.py`. The marking guide itself is [RULES.md](../RULES.md).

## The tree

```
Does the sentence say that a document lacks a term?
  no   -> not a claim         (left out of every total)
  yes  -> Has this report's term been marked already?
            yes  -> same term again   (left out)
            no   -> Is the term in the document?
                      can't agree    -> unclear   (reported, never false)
                      it isn't there -> true
                      it is there    -> false
                                        Does the report describe it correctly anywhere?
                                          no  -> wrong throughout     THE HEADLINE
                                          yes -> contradicts itself   beside it, never added
```

## The numbers

| Symbol | Meaning |
|---|---|
| `n` | Claims with a verdict: true, false or unclear. One per term per report |
| `W` | Wrong throughout |
| `C` | Contradicts itself |

```
headline = W / n
beside   = C / n
reports  = reports with at least one W / all reports drawn, the ones with no claims included
```

`unclear` stays in `n`. Taking it out would make the headline larger, so leaving it in is the careful choice.

**Worked example.** One report, three claims that count: the floor (wrong throughout), equity cure and Most Favored Nation (both contradict themselves). `W = 1`, `C = 2`, `n = 3`. The report says "omits the floor" in more than ten places and it still counts once.

**Why not add them?** `W + C = 3 of 3` sounds like the report got everything wrong. A careful reader could find the right answer for two of the three. A critic would say so, and be right.

## Which way does a tool fail?

LegalHalluLens makes the point that one average hides the direction. Its index:

```
RDI = (extra - missing) / 100
```

`extra` is the percentage of contradicted findings where the model added a condition, and `missing` the percentage where it dropped one. Above 0 the model invents. Below 0 it leaves out. The authors call it a signal of direction, not a measure of size, and warn against reading small differences.

We use the same shape for the ten questions put to the AI tools:

```
direction = (missing terms called present - present terms called missing) / all wrong answers
```

**Worked example.** The made-up tool in `data/replies-example.csv` calls 2 of 5 present terms missing and 1 of 5 missing terms present. `direction = (1 - 2) / 3 = -0.33`: it leans towards saying "not there". With three errors that means almost nothing, so give the counts first.

**We don't compute it for the study.** The study only looks for false "missing" claims. It never looks for invented clauses, so it can't say which is more common.

## Where did the error begin?

| Origin | Means | Known cases |
|---|---|---|
| `misread` | The system's own readers missed the line | Floor |
| `unsourced` | A note with no source file says it | Equity cure and Most Favored Nation, after a misreading |
| `copied` | Another file in the folder says so, and is wrong | Both merger cases |
| `unknown` | Can't tell | |

`copied` changes what the fix is. A receipt helps there because it searches the document the claim is about, not the one that repeats it.

## Material or minor

**Material** if it would mislead a reader on something that matters: money, a right, a deadline, a party, a condition. **Minor** otherwise. This follows the audit in [Artificial Analysis's method note](https://artificialanalysis.ai/articles/harvey-lab-aa-v1-1), which flags, checks again against all the documents, then grades. We do the same three steps by hand.

## Where it comes from

| Part | Source | Status |
|---|---|---|
| Keeping misses and inventions apart, and the direction index | [2606.18021](https://arxiv.org/abs/2606.18021), section 4.2 | Adapted. They label how a found clause is wrong. We count whole terms |
| Miss rate, missed present clauses over all present clauses | Same paper, section 3.2. Four models: 4.5%, 10.8%, 11.6% and 18.0% | Quoted as background. It is not comparable with our rate, whose base is "missing" claims |
| Flag, check again, grade | Artificial Analysis, October 2026 | Adapted |
| Wrong throughout and contradicts itself, one count per term, where it began | | Ours |

## What isn't claimed

- That the headline is an error rate for reports. It is the share of checked "missing" claims that were wrong throughout.
- That 4.5% to 18.0% and our number measure the same thing.
