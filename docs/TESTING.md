# Testing

```bash
uv run pytest                          # 67 tests, about 10 seconds, no network
uv run uncited-no repair-test          # 5 of 5, 0 of 20
uv run uncited-no repair-test --plain  # 4 of 5, 0 of 20
```

## What was run, and what came out

On Dec 31, 2026, in a Linux container with Python 3.12.

| Check | Result |
|---|---|
| All tests | 67 passed |
| `check` on the credit report | 55 sentences, all three known errors with their line in the first ten |
| `check` on the merger report | 50 sentences, both known errors with their line in the first ten |
| Named the right document | 103 of 105 sentences |
| Receipt on the five known errors | 5 of 5 stopped |
| Receipt on 20 absent terms | 0 of 20 held |
| Search on CUAD, 4,410 clauses | 83.2% in the first ten, 89.2% in the first twenty |
| Quotes in `data/cases.json` | Every one matches its file, word for word |
| The package, built and installed in a clean folder | `receipt` runs |
| The marking page, driven by a script against the real server | Pick a line, save, go on, search, keys, back: no errors |
| The PDF draft and the picture | Built, every page looked at |

## Not tested, so test it

| What | How | When |
|---|---|---|
| **The marking page in a real browser on your Mac** | `uv run uncited-no mark --practice`, and do three claims | Before you mark for real |
| The real release files | `uv run uncited-no verify release/zips` | After the download |
| `frame` and `draw` on the real release | They ran on pretend folders laid out like the examples in the Irys repo. Look at the first three reports by hand | Before you mark |
| Reports made of odd files | Look for `NOT READ` in the output of `draw` | Same |
| macOS | `uv sync && uv run pytest` | First thing |

To try the page before the download, use the two known reports:

```bash
uv run uncited-no mark --practice
```

Practice marks go to `study-practice/marks.csv`, never into the study.

## What each test file guards

| File | Guards |
|---|---|
| `test_cases.py` | The five cases. If someone edits an example, a quote or a note id, it fails |
| `test_reading.py` | No text gets lost, above all tracked insertions. Unread files are named |
| `test_search.py` | The formulas in the maths files, the choice of document, what a receipt may say |
| `test_study.py` | The draw never changes, marks survive a crash, the two kinds stay apart, the paper refuses gaps |

## The CUAD test

Not part of `pytest`, because the data is 18 MB. Get it as [REPOS.md](REPOS.md#cuad) says, then:

```bash
uv run python scripts/search_recall.py refs/cuad-data/CUADv1.json
uv run python scripts/search_recall.py refs/cuad-data/CUADv1.json --no-names
```
