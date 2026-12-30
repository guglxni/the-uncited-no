# Ranges

Why every rate comes with a range, and why ours is wider than a calculator gives. Code: `wilson()`, `within()`, `clustered()`, `bootstrap()` and `none_seen()` in `src/uncited_no/stats.py`. Test: `tests/test_study.py`.

## The Wilson range

For `x` hits out of `n`, with `p = x / n` and `z = 1.96` for 95%:

```
middle = ( p + z²/2n ) / ( 1 + z²/n )
half   = z × sqrt( p(1 - p)/n + z²/4n² ) / ( 1 + z²/n )
```

| Hits | Share | Range |
|---|---|---|
| 16 of 160 | 10% | 6.2% to 15.6% |
| 8 of 80 | 10% | 5.2% to 18.5% |
| 8 of 40 reports | 20% | 10.5% to 34.8% |
| 4 of 20 reports | 20% | 8.1% to 41.6% |
| 5 of 5 | 100% | 56.6% to 100% |
| 0 of 20 | 0% | 0% to 16.1% |

The simple formula, `p ± 1.96 × sqrt(p(1-p)/n)`, gives "100% ± 0" for 5 of 5, which is silly. Wilson doesn't.

**Going from 80 claims to 160 narrows the range from about 13 points to about 9.** That is what the second 20 reports buy.

## Claims come in reports

Four claims from one report aren't four separate pieces of evidence. If a system misread one contract, it may get several terms wrong at once. The measure of that is `icc`: 0 if claims in a report have nothing to do with each other, 1 if they always go together.

```
m      = average claims per report, weighted by claims = sum(size²) / sum(size)
effect = 1 + (m - 1) × icc
real n = n / effect
```

Then use Wilson with `real n`.

| 160 claims, 4 per report, 16 false | effect | real n | Range |
|---|---|---|---|
| `icc = 0` | 1 | 160 | 6.2% to 15.6% |
| `icc = 0.2` | 1.6 | 100 | 5.5% to 17.4% |
| `icc = 1`: all four false in 4 reports | 4 | 40 | 4.0% to 23.1% |

The share is 10% in every row. Only our certainty changes.

`icc` is estimated from the marks. With `k` reports, `n` claims, report sizes `s`, and report shares `p`:

```
between = sum( s × (p - overall)² ) / (k - 1)
inside  = sum of squared distances from each report's own share / (n - k)
s0      = ( n - sum(s²)/n ) / (k - 1)
icc     = (between - inside) / ( between + (s0 - 1) × inside ),   and never below 0
```

**A second opinion.** `bootstrap()` draws whole reports again and again, 10,000 times with a fixed seed, and takes the middle 95% of the shares. For the last row above it gives 2.5% to 20%. If it and the Wilson range differ a lot, the sample is small, and you should say so.

## When nothing goes wrong

If none of `n` claims is wrong throughout, the rate isn't zero. At 95% it is below:

```
1 - 0.05^(1/n),   about 3/n
```

| None of | True rate is probably below |
|---|---|
| 80 | 3.7% |
| 160 | 1.9% |

`tally` prints this by itself when it applies, using `real n`.

## How to write it

- "12 of 160 claims (7.5%, range 4.3% to 12.7%)". Count first, share next, range last.
- One decimal at most.
- For the known cases, just "five". They were found, not sampled, so they have no rate.

## Where it comes from

| Part | Source | Status |
|---|---|---|
| Wilson for small counts | [Brown, Cai and DasGupta, 2001](https://repository.upenn.edu/handle/20.500.14332/47517), which recommends it for small `n`. Only the summary page was opened | Taken as it is |
| `1 + (m - 1) × icc` | Kish, *Survey Sampling*, 1965. Read through [Wikipedia's article on the design effect](https://en.wikipedia.org/wiki/Design_effect), not the book | Taken as it is |
| Putting `real n` into Wilson | [Franco, Little, Louis and Slud, 2018](https://math.umd.edu/~slud/s770/SurveyConfidenceIntervals/JSSAM-2017-065-FINAL.pdf). They recommend Wilson and find that every range of this kind is a little too narrow when claims cluster | Taken, with their warning |
| The estimate of `icc` | The usual analysis-of-variance estimate | Standard formula. No source was opened for it |
| 3/n | Hanley's rule, as given in [Eypasch and others, BMJ 1995](https://pmc.ncbi.nlm.nih.gov/articles/PMC2550668). Only the summary was opened. The exact form is one line of algebra: solve `(1 - p)^n = 0.05` | Taken as it is |

## What isn't claimed

- That the range covers mistakes in marking or lines both searches missed. It covers only the luck of the draw.
