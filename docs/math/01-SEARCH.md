# Search

How the closest lines are found. Code: `src/uncited_no/search.py`. Test: `tests/test_search.py`.

## In one paragraph

The report says "the draft omits the 0.50% floor". We take that sentence, search the contract with it, and show the ten lines that share the most telling words. We repeat the search with other names for the same term and merge the lists. A person reads the ten lines. The search never decides.

## The score of a line

This is BM25, in the form Lucene uses.

| Symbol | Meaning |
|---|---|
| `N` | Lines in the file |
| `n(q)` | Lines that contain the word `q` |
| `f` | Times `q` appears in this line |
| `L`, `avgL` | Words in this line, and in the average line |
| `k1 = 1.5` | How fast repeats stop adding |
| `b = 0.75` | How much long lines are held back |

```
idf(q)  = ln( 1 + (N - n(q) + 0.5) / (n(q) + 0.5) )
score   = sum over the words q of the claim:  idf(q) × f / ( f + k1 × (1 - b + b × L / avgL) )
```

A rare word counts for more than a common one. That is why "floor" finds the floor and "term loan" alone doesn't.

**Words.** Capitals are dropped, common words like "the" are dropped, and endings are cut with the Snowball English stemmer, so "floors" matches "floor". One-letter pieces are dropped too, so "0.50%" becomes "50".

### Worked example

Three lines:

1. "The floor is 0.50% for term loans" becomes `floor 50 term loan`
2. "The margin is 4.25% for term loans" becomes `margin 25 term loan`
3. "The borrower pays the agency fee" becomes `borrow pay agenc fee`

Claim: "the draft omits the floor on term loans" becomes `draft omit floor term loan`.

All three lines have 4 words, so `L / avgL = 1` and each match is worth `idf × 1 / (1 + 1.5) = idf × 0.4`.

| Word | Lines with it | idf | × 0.4 |
|---|---|---|---|
| floor | 1 | ln(1 + 2.5 / 1.5) = 0.9808 | 0.3923 |
| term | 2 | ln(1 + 1.5 / 2.5) = 0.4700 | 0.1880 |
| loan | 2 | 0.4700 | 0.1880 |

Line 1 scores 0.7683, line 2 scores 0.3760 and line 3 scores 0. The test works the formula by hand and compares it with `bm25s`: they agree to six decimals.

## Merging the lists

A contract may use another name. "Interest rate floor" is just "Floor" in its definitions. So we run one search for the claim and one for each other name in `data/names.json`, then merge by rank:

```
merged(line) = sum over the searches that found it:  1 / (60 + rank)
```

This is reciprocal rank fusion. A line that is high in two lists beats a line that is first in one.

**Worked example.** Searches for "term loans" and "floor" both put line 1 first: `1/61 + 1/61 = 0.0328`. Line 2 is second in one of them: `1/62 = 0.0161`.

## Search the right file

This matters more than the formula. With every file of the case in one pile, the term sheet talks about the floor so much that it pushes the contract's own line down.

| Known error | Rank in one pile | Rank in the contract alone |
|---|---|---|
| Interest floor, "omits the agreed 0.50% SOFR floor" | 17 | **3** |
| Equity cure | 20 | **4** |
| Most Favored Nation | 5 | **1** |
| Financial resources of the buyer | 12 | **2** |
| Independence of the buyer | 1 | **1** |

`target()` guesses the file from the words of the claim: the file whose name shares the most words with it, with words before "omits" counting five times more than words after it. If no file name matches well, it takes the file that most of the report's claims are about. On the two known reports it named the contract under review for 103 of 105 sentences. A person can change it on the marking page. Three lines from the other files are always shown as well, because that is where a copied error shows up.

## How good is it on contracts nobody tuned it for?

CUAD holds 510 real contracts in which lawyers marked the clauses. For every marked clause we searched with "The agreement does not include [clause name]" and checked whether a marked line came up. `scripts/search_recall.py` does this in a few seconds.

| | First 10 | First 20 |
|---|---|---|
| 4,410 clauses in 475 contracts | **83.2%** (81.6 to 84.7) | 89.2% (87.9 to 90.4) |
| Without the list of other names | 81.9% | 88.3% |
| Only contracts of 100 lines or more | 76.1% | not measured |

- **Contracts:** 475 of the 510 have at least one marked clause once facts like the parties and the dates are left out.
- **Long contracts are harder,** and the real ones are long. Plan for one in four missed there, not one in six.
- **Weakest:** volume restriction (35%), covenant not to sue (38%), liquidated damages (52%).
- **It isn't the same task.** A real claim often borrows the contract's own words, which helps. A clause name alone has less to go on.
- An earlier run on 150 contracts, quoted in the plan, also gave 83% and 90%.

**What this means for the study.** A miss makes a false claim look true. So the count can come out too low, and never too high. This is why the rules ask for two searches by hand after the ten lines.

## Where it comes from

| Part | Source | Status |
|---|---|---|
| The score | Lucene's BM25 as set out in [BM25S](https://arxiv.org/abs/2407.03618), Lù 2024. `k1 = 1.5` and `b = 0.75` are the values that paper uses for Lucene | Taken as it is, from the `bm25s` package |
| Merging by rank, with 60 | [Cormack, Clarke and Büttcher, SIGIR 2009](https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf). They fixed 60 in a pilot and found the exact value not critical | Taken as it is |
| Turning "X is missing" into a search for X | [Fox and others, 2608.31016](https://arxiv.org/abs/2608.31016): list the facts, then check each one | Adapted. They check a clinical note against a transcript with an AI. We check a contract with a plain search and a person |
| Choosing the file, other names, three lines from elsewhere | | Ours |

## What isn't claimed

- That a line in the first ten proves the claim wrong. Many claims are true, and the ten lines then show nothing relevant.
- That the list of names is fair for the five known cases. It was written after we knew them. Its small effect on CUAD (1.3 points) is the honest measure.
