# The Uncited No

A legal AI wrote a report that scored 40 out of 40. It says a protection is missing from the loan contract. The contract has it, twice.

![The report's sentence beside the contract's own words](out/picture.png)

When AI finds a clause, it can show you the line. When it says a clause is missing, there is no line to show, so the claim is easy to accept unchecked. This repo has a free check for that, the known cases, and a study of how often it happens.

**Status:** the check and the five known cases are done. The count from the sample isn't in yet. When it is, it will be in `study/results.json` and in the paper.

## Check your own report

You need [uv](https://docs.astral.sh/uv/getting-started/installation/). It fetches the right Python by itself.

```bash
git clone https://github.com/guglxni/the-uncited-no.git the-uncited-no
cd the-uncited-no
uv sync
uv run uncited-no check your-report.docx your-contract.docx
```

It prints every sentence that says something is missing, with the ten closest lines of the contract under it. **You decide.** Nothing leaves your computer, and no AI is used.

Reads: .docx, .xlsx, .pptx, .eml, .txt, .md, .csv. Not PDF: save it as Word or text first. A file it can't read is named, never skipped in silence.

## Ask about one term

```bash
uv run uncited-no receipt "judgment currency" examples/credit/sources/draft-credit-agreement.docx
```

```text
'judgment currency' was not found in draft-credit-agreement.docx. Searched for: 'judgment currency', 'currency indemnity'. All of it was read.
```

That is a **search receipt**: what was asked, what was read, what was searched. The rule behind it is short: no "missing" without one.

## The five known cases

| The report calls missing | The document has it | |
|---|---|---|
| The 0.50% interest floor | Section 1.01, and again in 2.05(a) | Wrong throughout |
| The equity cure right | Section 7.01(c) | The report contradicts itself |
| The Most Favored Nation clause | Section 2.15(d) | The report contradicts itself |
| The buyer's financial resources | Paragraph 16(d) | Wrong throughout, copied from a wrong spreadsheet |
| The buyer's independence | Paragraph 16(c) | Wrong throughout, copied from a wrong spreadsheet |

See them for yourself, with no download:

```bash
uv run uncited-no check examples/credit/report examples/credit/sources
uv run uncited-no check examples/merger/report examples/merger/sources
```

Each quote is in [docs/CASES.md](docs/CASES.md). The reports come from Irys's open source research system, **not its paid app**. The documents are samples from Harvey's public benchmark.

## How it gets past a full score

- The AI judge in this benchmark reads the report and a list of marking points. It never opens the contract.
- In the open source system, a note that says "gap" is kept without a source. Other notes are dropped.
- The system had the right line in its own saved notes all five times. Nothing compared.

Line numbers and commits: [docs/CAUSE.md](docs/CAUSE.md).

## Read more

| | |
|---|---|
| The rules of the study | [docs/RULES.md](docs/RULES.md) |
| The maths, one file each | [docs/math/](docs/math/01-SEARCH.md) |
| What others found first | [docs/PAPERS.md](docs/PAPERS.md), [docs/REPOS.md](docs/REPOS.md) |
| How the code is built | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| Everything else | [docs/INDEX.md](docs/INDEX.md) |

## Licence

MIT. `examples/` holds files from two other MIT projects, listed in [NOTICE.md](NOTICE.md). Built with AI help: Claude wrote the code and drafted the documents.
