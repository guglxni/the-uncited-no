# Architecture

One Python package, no database, no server on the internet, no model calls. Files go in, a person decides, files come out.

```mermaid
flowchart LR
  subgraph check [The checker, for anyone]
    R[Report] --> C[claims.py<br>sentences that say missing]
    D[Documents] --> L[reading.py<br>lines, each with a place]
    C --> S[search.py<br>closest lines]
    L --> S
    S --> P[A person reads and decides]
  end
  subgraph study [The study]
    REL[Release v2.0] --> F[sample.py<br>frame and draw]
    LAB[harvey-labs v1.0] --> F
    F --> M[marking.py<br>marking page]
    S --> M
    M --> CSV[(study/marks.csv)]
    CSV --> T[stats.py<br>counts and ranges]
    T --> PDF[paper.py<br>PDF]
  end
  L --> RC[receipt.py<br>held, or not found]
  CSV --> RT[repair-test]
  RC --> RT
```

## The parts

| File | Its one job | Doesn't |
|---|---|---|
| `reading.py` | Turn files into numbered lines, and list what it couldn't read | Fetch, run or extract anything |
| `claims.py` | Find sentences that say something is missing | Decide if they are true |
| `search.py` | Pick the document a claim is about, and rank its lines | Use a model |
| `receipt.py` | Say what was asked, read, searched and found for one term | Say "missing" |
| `sample.py` | Decide which reports and claims get checked, in a fixed order | Look at any result |
| `marking.py`, `marking.html` | Show a claim beside its lines, and save the answer | Suggest an answer |
| `stats.py` | Counts, ranges, agreement | Round or word anything |
| `board.py` | Read the notes an Irys run saved | Change them |
| `paper.py` | Build the PDF and the picture with Typst | Accept a number typed by hand |
| `cli.py` | One command for each job | Hold logic that another file needs |

About 1,480 lines in all, the marking page included.

## The files

| File | Made by | In git? |
|---|---|---|
| `data/names.json` | Hand | Yes. Frozen at `rules-v1` |
| `data/cases.json`, `known-claims.json`, `ten-questions.json` | Hand, checked by tests | Yes |
| `data/release-assets.json` | The release page | Yes |
| `study/frame.csv` | `frame` | Yes |
| `study/sample.csv`, `study/claims.json` | `draw` | Yes |
| `study/marks.csv` | The marking page | Yes. Commit at each break |
| `study/recheck.csv` | The second look | Yes |
| `study/replies.csv` | Hand, from the AI chats | Yes, with the full replies beside it |
| `study/results.json` | `tally` | Yes |
| `paper/facts.json` | Aaryan | Yes |
| `out/` | `paper` | The picture and the final PDF, not the draft |
| `release/`, `refs/` | Downloads | No |

### One line, as the code sees it

```python
Passage(file="draft-credit-agreement.docx", n=267,
        text='"Floor" means (a) with respect to Term Loans, 0.50% per annum, ...',
        where="Section 1.01 ...")
```

`n` counts from 1 in reading order. The same file always gives the same numbers.

### One mark

`id, task, term, target, verdict, kind, weight, line, place, origin, notes_had_it, names, note, claim, marked_at`

`verdict` is `true`, `false`, `unclear`, `not_a_claim` or `same_term`. **True means the report is right: the thing really is missing.** A `false` needs `line`, `kind` and `weight`, or it isn't saved.

### One receipt

```json
{ "asked": {...}, "read": {...}, "searched": [...], "found": [...], "closest": [...],
  "covers_question": true, "result": "not found", "say": "..." }
```

See it whole: `uv run uncited-no receipt "judgment currency" examples/credit/sources/draft-credit-agreement.docx --json`

## How a claim gets its lines

1. `claims.find(report)` returns each sentence once, with the text around it when the sentence is short or in a table.
2. `search.target(claim)` picks the document. Words before "omits" count five times more than words after it, because the draft omits what the term sheet agreed.
3. `search.beside(claim)` runs one search for the claim and one for each other name, merges them by rank, and returns ten lines from that document and three from the rest.
4. The page adds what else the report says about the term, so that "contradicts itself" can be seen.

## Decisions, and why

| Decision | Instead of | Why |
|---|---|---|
| Our own Word reader, on `lxml` | `python-docx` alone | `python-docx` skips tracked insertions. A term added as a tracked change would look missing, and we would make the very error we study. `python-docx` stays in the tests, which also prove that it skips them |
| Search one document | Search all in one pile | In one pile the right line came 17th and 20th for two of the five cases. Alone it came 3rd and 4th |
| Keyword search | Meaning-based search with a model | It runs offline, gives the same answer each time, and a reader can see why a line came up. It costs some misses, measured on CUAD |
| Several names, merged by rank | One longer query | A longer query waters down the rare words |
| A person decides | An AI judge | The paper this comes from shows judges are weak at exactly this |
| CSV files in git | A database | Anyone can open them, and git shows when each changed |
| A page from Python's own server | A web app | Nothing to install, and no contract leaves the computer |
| Typst | Word or a slide tool | The PDF is built from the results file, so no number can be typed wrong |
| `harvey-labs` at tag `v1.0` | The newest | Irys ran v1.0. Later versions may change documents or marking points |

## Safety

- **Documents are untrusted.** XML is parsed with entities and network off. Zips are read in memory. Nothing in a document is run.
- **The marking server** listens on 127.0.0.1, refuses other host names, takes only JSON, and the page writes text with `textContent`. So a web page open in another tab can't save a mark.
- **Marks are saved** to a temporary file, then swapped in. A crash leaves the old file or the new one, never half.
- **No secrets exist here.** If one turns up in a diff, something is wrong.

## If you extend it

| To add | Change |
|---|---|
| A file type | One function in `reading.py` that returns a list of lines, one entry in its table of readers, one test |
| A way to say "missing" | `SAYS_MISSING` in `claims.py`, one line in `test_claim_words` |
| A name | `data/names.json`. After the study only |
| A receipt inside another tool | Call `receipt.make(term, reading.read(paths), files)` and print only `say` |
