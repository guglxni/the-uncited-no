# Sampling

How reports and claims are drawn so that nobody can say we picked them. Code: `src/uncited_no/sample.py`. Test: `tests/test_study.py`.

## The frame

The list we draw from. A report is in if all of these hold:

1. It is in release v2.0 of the Irys repo, in one of five areas: corporate-ma, intellectual-property, real-estate, banking-finance, antitrust-competition.
2. It passed every marking point.
3. The task name starts with compare, review, identify, analyze or extract. Drafting tasks make new documents, so "missing" means something else there.
4. It isn't one of the two tasks that found the problem. The credit agreement task is in the benchmark twice, under banking-finance and corporate-ma, and both are out.
5. It is the only one with its name. When a task sits in two areas, the first in the fixed order stays.

**How many is that?** Not known until you have the files. What is known:

| | Count | From |
|---|---|---|
| Tasks in the five areas | 422 | Harvey's task list |
| Of those, with one of the five verbs | 240 | Harvey's task list |
| Full-score reports in the five areas | 125 | The release page: 42 + 55 + 14 + 7 + 7 |

If full scores were spread evenly, about 71 would qualify (`125 × 240 / 422`). They probably aren't. Irys's own analysis of an earlier run says drafting tasks did far better than compare and identify tasks. **So the frame may hold fewer than 40, or even fewer than 20.**

**The rule for that, fixed now:** add areas in this order until there are enough: corporate-governance, data-privacy-cybersecurity, international-trade-sanctions, healthcare-life-sciences, environmental-esg. If all ten still hold too few, take every report and say so. `uv run uncited-no frame` does this and prints what it did.

## The draw

Each task gets a number that nobody chose:

```
order(task) = SHA-256( "the-uncited-no/v1" + newline + task name without its area )
```

Sort by it and take the first `n`.

**Worked example.**

| Task name | Order starts with | Place |
|---|---|---|
| compare-spa | 8e9510db799b | 1 |
| review-lease | 9b379e156eae | 2 |
| identify-gaps | f8062e40dcc0 | 3 |

- **Random enough:** SHA-256 output has no pattern that would favour a kind of report.
- **Checkable:** anyone can recompute it, in any language.
- **Nested:** the first 20 are the first half of the 40. So you can start with 20 and go on, and no work is lost.

The seed is in the code and gets pushed with the rules, before the data arrives. Changing it afterwards would be picking.

## 20 or 40, decided by the clock

Say you mark 20, look at the result, and go on only if you don't like it. Then the number is no longer honest, because the stopping depended on the answer. So:

**Decide by time, not by the tally.** Don't run `tally` until marking is over. If the first 20 are done by the time in PLAN.md, go on to 40. If not, stop at 20.

## The claims

Inside a report the same trick orders the sentences that say something is missing. Go down the list. Skip sentences that aren't claims, and terms you already marked. **Stop at four terms.** A report with fewer has fewer, and one with none stays in the count of reports.

Four, so that one long report can't take over the total. That also means a claim in a report with many has a smaller chance of being picked than one in a report with few. So the headline is about **the claims checked**, up to four per report. It isn't the share among all claims in all reports. The share of reports with at least one error is simpler, but it depends on the limit of four too: checking more would find more.

## The second look

After marking: every false claim, every unclear one, and 20 of the true ones, in a new random order with the first answers hidden. See [06-AGREEMENT](06-AGREEMENT.md).

## Where it comes from

| Part | Source | Status |
|---|---|---|
| Random draw from a fixed list, rules public first | Standard survey practice | Standard |
| Ordering by a hash of a public seed | Common in software testing | Standard, our code |
| Spare areas in a fixed order, the clock rule, four terms per report | | Ours |

## What isn't claimed

- Anything about reports with less than full marks, other areas, other systems or Irys's paid app.
