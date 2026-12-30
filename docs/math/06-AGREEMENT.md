# Agreement

One person marks everything, so how much of the result is that person's mood? Code: `recheck()` in `src/uncited_no/sample.py`, `kappa()` in `src/uncited_no/stats.py`. Test: `tests/test_study.py`.

## The second look

`uv run uncited-no mark --second` shows again every false claim, every unclear one and 20 true ones, shuffled, with the first answers hidden. Do it after a break of an hour or more.

## Agreement beyond luck

```
agree  = claims with the same answer both times / claims looked at twice
luck   = sum over the answers of (share in round 1 × share in round 2)
kappa  = (agree - luck) / (1 - luck)
```

1 means the same every time. 0 means no better than luck.

**Worked example.** 40 claims, 25 true and 15 false in round one. In round two, 2 of the 25 become false and 1 of the 15 becomes true.

```
agree = 37 / 40 = 0.925
round 1: 25 true, 15 false.  Round 2: 24 true, 16 false.
luck  = (25/40 × 24/40) + (15/40 × 16/40) = 0.375 + 0.150 = 0.525
kappa = (0.925 - 0.525) / 0.475 = 0.842
```

Give both numbers and the count: "the two rounds agreed on 37 of 40 (kappa 0.84)". When nearly every answer is the same, kappa can come out low although the rounds almost always agree. Then the plain count tells the reader more.

## What to do with a changed answer

1. Look at the claim a third time, with both answers in view.
2. Settle it. If you still can't, it is `unclear`.
3. Put the final answer in `study/marks.csv`, with the reason in the note.
4. Keep `study/recheck.csv` as it was. The agreement is computed from it, and the paper says how many answers changed.

## Where it comes from

| Part | Source | Status |
|---|---|---|
| Kappa | Cohen, 1960, *Educational and Psychological Measurement*. The paper is behind a paywall and wasn't opened. The formula is given in [Wikipedia's article](https://en.wikipedia.org/wiki/Cohen%27s_kappa) | Taken as it is |
| The warning about lopsided answers | [Gwet, 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8243202), who reports known cases where kappa is low although raters nearly always agree | Taken |
| Marking twice with the first answers hidden | Standard practice | Standard |

## What isn't claimed

- That agreeing with yourself makes you right. It shows that the rules are clear enough to follow twice. A lawyer's look at the five cases is worth more, and the paper lists that as a limit.
