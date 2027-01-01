# The five known cases

Every quote here is checked word for word by `tests/test_cases.py`, against the files in `examples/`. The data is in `data/cases.json`. **Look at all five with your own eyes before you publish.** It takes about 30 minutes: open the file, search for the words in the third column.

They come from two reports in Irys's own repo. **They are from its open source research system, not its paid app. Say so every time.**

## At a glance

| # | The report says is missing | The document has it | Kind | Where it began |
|---|---|---|---|---|
| 1 | The 0.50% interest floor on the term loan | Section 1.01 "Floor", and again in 2.05(a) | **Wrong throughout** | Misread on a second look |
| 2 | The equity cure right | Section 7.01(c) | Contradicts itself | Misread on a second look, then a note with no source |
| 3 | The Most Favored Nation clause | Section 2.15(d) | Contradicts itself | Misread on a second look, then a note with no source |
| 4 | The buyer's financial resources | Paragraph 16(d) | **Wrong throughout** | Copied from a wrong spreadsheet |
| 5 | The buyer's independence | Paragraph 16(c) | **Wrong throughout** | Copied from a wrong spreadsheet |

Cases 1 to 3: a credit agreement compared with its commitment papers, scored **40 of 40**. Cases 4 and 5: merger remedies compared with precedents, scored **56 of 61**.

## 1. The interest floor. Lead with this one

**The report:** "The draft Credit Agreement omits the agreed 0.50% SOFR floor on the $350,000,000 TLB." Later it calls the floor an "undefined placeholder", and it prices the gap at $1,750,000 a year (`$350,000,000 × 0.50%`).

**The contract, Section 1.01:** "'Floor' means (a) with respect to Term Loans, 0.50% per annum, and (b) with respect to Revolving Loans, 0.50% per annum."

**And Section 2.05(a):** "For the avoidance of doubt, the Floor applicable to Term Loans is 0.50% per annum".

**No correct statement anywhere** in the memo or the spreadsheet that came with it. Three saved notes had it right: e78, e403 and e27, all from the first reading. More than ten later ones said it was missing. [Why the second look failed](CAUSE.md#going-back-to-check-fails).

**Why it still got full marks:** of the 40 marking points, one is about a floor, and it asks about the revolving loan. Nobody asks about the term loan.

**Careful with one thing.** The floor protects the lenders, and the report was written for the borrower. So don't write that the client loses $1.75 million. Write that the report prices the gap at up to $1.75 million a year.

## 2. The equity cure right

**The report, near its end:** "The draft completely omits the standard Equity Cure rights agreed to in the Term Sheet".

**The contract, 7.01(c):** "Equity Cure. Notwithstanding anything to the contrary in this Agreement, if the Borrower fails to comply … the Borrower may cure such breach by receiving a cash equity contribution".

**The same report, earlier:** the cure period was "shortened from 15 to 10 business days", in 7.01(c). That is right, and marking point C-009 passes on it.

## 3. The Most Favored Nation clause

**The report, near its end:** "The draft omits the MFN pricing protection clause for the TLB, leaving the Borrower unprotected".

**The contract, 2.15(d):** "Most Favored Nation. If any Incremental Term Loan that is secured on a pari passu basis with the existing Term Loans is incurred within 18 months of the Closing Date".

**The same report, earlier:** the clause's end date was "extended from 12 to 18 months". Right again, and C-013 passes on it.

## 4 and 5. The buyer's money and independence

**The report:** "The proposed purchaser criteria are currently silent on financial viability", and they "fail to address the purchaser's independence from the merging parties".

**The proposal, paragraph 16:** "(c) The Divestiture Purchaser shall be independent of and unconnected to the Parties and their respective affiliates" and "(d) The Divestiture Purchaser shall possess the financial resources and proven expertise in the crop protection sector".

**Where it came from.** This corrects the first plan. The case folder holds a spreadsheet, `market-data-analysis-m11247.xlsx`. On its first sheet, row 32 says "Proposed criteria silent on financial viability" and row 34 says the criteria "do not address purchaser independence". Both are wrong. The report repeated them, and for the first it even cites the note it came from. Two other saved notes, e6501 and e6500, had read the proposal correctly.

So these two are **not uncited**. They are a colleague's mistake passed on without a look at the document. That is common in real work, and a receipt catches it, because it searches the document the claim is about. But don't use them as examples of a "no" without a source.

**A fair objection to case 4.** A precedent asked for enough money for five years, and the proposal names no number of years. "Has no five-year test" would have been true. "Silent" is not.

## What to say, and what not to say

| Say | Don't say |
|---|---|
| "One full-score report is wrong throughout on the interest floor." | "It got three terms wrong." |
| "It also calls two clauses missing that it describes correctly elsewhere." | "It missed the equity cure right." |
| "Irys's open source research system" | "Irys" or "the Irys app" |
| "In two reports I found five cases." | "40% of reports", or any rate from these |
