# Papers

What each one says, what we took and what we made up. All three main papers are preprints on arXiv, read in full as PDFs on Dec 31, 2026. No code was copied from any of them.

## 1. LLM Judges Verify Presence, Not Absence

Fox, Markham, Lail and Karotsieris, Aug 31, 2026. [arXiv 2608.31016](https://arxiv.org/abs/2608.31016)

**What it says.** AI judges are good at spotting something added to a clinical note and poor at spotting something left out. 500 pairs of notes, one good and one spoiled, eight ways to set up the judge. Told apart correctly: 79% to 94% of additions, 50% to 63% of omissions, where 50% is a coin toss. Listing the facts first and checking each one helped: 24.6% of flawed notes caught at 2.7% false alarms. A tuned prompt reached 36.9% at 6.2%.

**What we took.** Turn "is anything missing?" into a list, and look up each item. Each "X is missing" becomes a search for X.

**What differs.** They look for what a **note** leaves out of a conversation. We look for what a **report** wrongly calls missing from a document. Theirs is a miss by the writer, ours a false "no" about the source. We use a plain search and a person, not a model.

**Don't say:** that this paper found our error. It didn't look for it.

**Where:** `claims.py`, `search.py`, [01-SEARCH](math/01-SEARCH.md).

## 2. When Absence Is Evidence (CROWN-QA)

Min, Edemacu, Cho, Choi, Jang and Kim, Aug 5, 2026. [arXiv 2608.04591](https://arxiv.org/abs/2608.04591)

**What it says.** Finding nothing proves nothing, unless you read everything that matters. With plain prompting, three models said "no" too soon more often than they held back too long: 37.2% against 21.6%, 40.8% against 11.8%, and 76.0% against 0.9%. Asking for a certificate with three fields helped: the scope of the question, the scope of the evidence, and whether the second covers the first. Most of the errors left were in the field about coverage.

**What we took.** The three fields, as `asked`, `read` and `covers_question`. And two error rates kept apart, for the test of AI tools.

**What differs.** There a model fills in the certificate. Here code does, from the files it opened and the names it tried. They tested made-up records, conference papers and drug labels, not contracts.

**Where:** `receipt.py`, `closure()` in `stats.py`, [02-RECEIPTS](math/02-RECEIPTS.md).

## 3. LegalHalluLens

Yadav and Gurugubelli, Jun 16, 2026. [arXiv 2606.18021](https://arxiv.org/abs/2606.18021). [Code](https://github.com/lalitdv9/LegalHallulens), Apache-2.0

**What it says.** Four models, 510 contracts, 249,252 answers. The models missed a clause that was there 4.5%, 10.8%, 11.6% and 18.0% of the time. One average hides which way a model fails, so the authors add an index: above zero it invents, below zero it leaves out.

**What we took.** Keep the two directions apart. The shape of the index, for the ten questions only.

**What differs.** Their base is every clause that is present. Ours is every "missing" claim in a finished report. **The two numbers can't be compared.** Quote theirs as background.

**Where:** `direction()` in `stats.py`, [03-VERDICTS](math/03-VERDICTS.md).

## 4. Harvey LAB-AA v1.1

Artificial Analysis, Oct 8, 2026. [Method note](https://artificialanalysis.ai/articles/harvey-lab-aa-v1-1), not a paper.

**What it says.** On 120 private tasks, a second check now looks for invented or contradicted content: flag, check again, then grade as material or minor. More than 60% of the results that would have passed had a material error.

**What we took.** The three steps, done by hand, and the two grades.

**What differs.** They don't report false "missing" claims as a kind of their own.

## The maths

| Paper | Used for | How much was read |
|---|---|---|
| [BM25S](https://arxiv.org/abs/2407.03618), Lù, 2024 | The score of a line | The formulas |
| [Reciprocal rank fusion](https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf), Cormack, Clarke and Büttcher, 2009 | Merging searches | In full |
| [Interval estimation for a proportion](https://repository.upenn.edu/handle/20.500.14332/47517), Brown, Cai and DasGupta, 2001 | Why Wilson | Summary only |
| [Ranges for survey shares](https://math.umd.edu/~slud/s770/SurveyConfidenceIntervals/JSSAM-2017-065-FINAL.pdf), Franco, Little, Louis and Slud, 2018 | Wilson with a smaller real count | In part |
| [Three over n](https://pmc.ncbi.nlm.nih.gov/articles/PMC2550668), Eypasch and others, 1995 | When nothing is found | Summary only |
| [Agreement when answers are lopsided](https://pmc.ncbi.nlm.nih.gov/articles/PMC8243202), Gwet, 2021 | The warning about kappa | In part |
| Cohen's kappa, 1960 | Marking twice | Through [Wikipedia](https://en.wikipedia.org/wiki/Cohen%27s_kappa), the paper is behind a paywall |
| Design effect, Kish, 1965 | Claims from one report | Through [Wikipedia](https://en.wikipedia.org/wiki/Design_effect), not the book |

## The data and the rule

| Source | Used for |
|---|---|
| [CUAD](https://arxiv.org/abs/2103.06268), Hendrycks and others, 2021 | Measuring the search. Summary page read, data used |
| [OpenVEX](https://github.com/openvex/spec/blob/main/OPENVEX-SPEC.md) | "a VEX statement MUST include either a status justification or an impact_statement" |
| [Nair, 2026](https://arxiv.org/abs/2612.06042) | The rule isn't always kept: none of SUSE's 8.8 million "not affected" statements gave a reason. Good to mention if someone says security has solved this |

## Look for new ones before you publish

Search arXiv for "omission", "absence", "false negative claims", "legal report hallucination", from September 2026 on. If someone counted false "missing" claims in finished reports, credit it in the first half page.
