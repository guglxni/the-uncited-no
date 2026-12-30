# Requirements

**Must** is needed for Jan 1. **Cut** says what goes first if time runs out. The last column is what proves it.

## Reading files

| # | It must | Proof |
|---|---|---|
| R1 | Read Word files, with table rows kept as one line, and headers, footnotes and comments | `test_reading.py` |
| R2 | Count tracked insertions as text, and leave tracked deletions out | `test_reading.py` |
| R3 | Read Excel, PowerPoint, mail, text, Markdown and CSV | `test_reading.py` |
| R4 | Name each file it can't read, with the reason | `test_reading.py` |
| R5 | Give each line a place: file and passage number | `test_reading.py` |
| R6 | Never run, extract or fetch anything from a document | XML parser with no entities and no network |

## Finding claims

| # | It must | Proof |
|---|---|---|
| R7 | List every sentence that says something is missing, in the report's order | `test_cases.py` |
| R8 | Give each claim the same id every time | `test_study.py` |
| R9 | Not split a sentence at "Section 2.15" or "No. 4" | `test_cases.py` |

## Searching

| # | It must | Proof |
|---|---|---|
| R10 | Show the ten closest lines of the document the claim is about | `test_cases.py`: all five within ten |
| R11 | Show three lines from the other files | `test_search.py` |
| R12 | Search other names from `data/names.json` | `test_search.py` |
| R13 | Let a person change the file and search by hand | Marking page |
| R14 | Match the formula in `docs/math/01-SEARCH.md` | `test_search.py`, to six decimals |

## Receipts

| # | It must | Proof |
|---|---|---|
| R15 | Hold a claim as soon as one of its names appears | `test_search.py` |
| R16 | Say "not found in the parts read" when a file couldn't be read, or only one name was tried | `test_search.py` |
| R17 | Never print that a term is missing | `test_search.py` |
| R18 | Record each file's SHA-256 | `test_search.py` |

## The study

| # | It must | Proof |
|---|---|---|
| R19 | Leave out the two reports that found the problem | `test_study.py` |
| R20 | Draw the same reports each time, with the first 20 inside the 40 | `test_study.py` |
| R21 | Save each mark at once, so that a crash loses nothing | `test_study.py` |
| R22 | Refuse a "false" without its line, kind and weight | `test_study.py` |
| R23 | Stop at four terms per report | `test_study.py` |
| R24 | Hide the first answers in the second look | `test_study.py` |
| R25 | Keep "wrong throughout" and "contradicts itself" apart | `test_study.py` |
| R26 | Give each rate a range that allows for claims from one report | `test_study.py` |

## The paper

| # | It must | Proof | Cut |
|---|---|---|---|
| R27 | Take every number from a file | `paper.py` | No |
| R28 | Refuse to build while something is missing | `test_study.py` | No |
| R29 | Name the AI tools used and what worked well | `paper.typ` | No |
| R30 | Be under 5 MB | The command prints the size | No |
| R31 | Compare AI tools on ten questions | `uncited-no tools` | Second |

## For everything

- No key, account, model or network after `uv sync`.
- Python 3.12 or 3.13. Every package pinned in `uv.lock`.
- The marking page works with the keyboard and in dark mode, and only on this computer.
- Each public file from another project keeps its licence, in `NOTICE.md`.
