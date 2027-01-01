# Repos

What to clone, the command, and what each one is for here. Every address was opened and every commit checked with `git ls-remote` on **Dec 31, 2026**.

**You need three things:** this repo, one folder of Harvey's documents, and the release files from Irys. Everything else is optional.

## 1. Before you start

```bash
gh auth status                       # must show github.com and your name
git --version && uv --version
```

If `gh` isn't signed in: `gh auth login`, then GitHub.com, HTTPS, sign in with a browser.

```bash
cd /Volumes/MacExt/the-uncited-no    # the folder with these files
uv sync                              # Python 3.12, bm25s, lxml, numpy, openpyxl, PyStemmer
uv run pytest
mkdir -p refs release/zips           # git ignores both
```

You don't clone `bm25s` or `PyStemmer` to use them. `uv sync` installs them, pinned with checksums in `uv.lock`.

## 2. Download the study files

### harvey-labs: the documents behind each report

[github.com/harveyai/harvey-labs](https://github.com/harveyai/harvey-labs), MIT. The newest version holds over 63,000 files, so take only what you need. **Use tag `v1.0`:** it is the version the Irys run used.

```bash
gh repo clone harveyai/harvey-labs refs/harvey-labs -- --filter=blob:none --sparse --branch v1.0
git -C refs/harvey-labs sparse-checkout set --no-cone '/docs/' '/evaluation/' '/LICENSE'
git -C refs/harvey-labs rev-parse HEAD
# 1da4750171bc5a534960b3d82d15ba7fd2cf653f
```

Git warns about a "detached HEAD". That is right for a tag. Later, `uv run uncited-no draw` prints the one command that fetches the documents of the drawn reports:

```bash
git -C refs/harvey-labs sparse-checkout add '/tasks/AREA/TASK/' ...
```

| Use | For |
|---|---|
| `tasks/AREA/TASK/documents/` | What each claim is checked against |
| `tasks/AREA/TASK/task.json` | The marking points, to see whether anyone asked about the term |
| `evaluation/prompts/rubric_criterion.txt` | Proof that the judge never gets the documents |

### irys-stateful-swarms: the reports, the notes and the code

[github.com/dl1683/irys-stateful-swarms](https://github.com/dl1683/irys-stateful-swarms), MIT. The repo is 173 MB. **The finished reports aren't in it.** They are attached to [release v2.0](https://github.com/dl1683/irys-stateful-swarms/releases/tag/v2.0).

```bash
# The five areas, 57 MB
gh release download v2.0 -R dl1683/irys-stateful-swarms -D release/zips \
  -p 'corporate-ma.zip' -p 'intellectual-property.zip' -p 'real-estate.zip' \
  -p 'banking-finance.zip' -p 'antitrust-competition.zip'

# Compare them with the checksums on the release page
uv run uncited-no verify release/zips

# Unpack each into its own folder
for z in release/zips/*.zip; do unzip -q -n "$z" -d "release/$(basename "$z" .zip)"; done

uv run uncited-no frame
```

If `frame` finds fewer than 40, get the spare areas the same way and run it again:

```bash
gh release download v2.0 -R dl1683/irys-stateful-swarms -D release/zips --skip-existing \
  -p 'corporate-governance.zip' -p 'data-privacy-cybersecurity.zip' \
  -p 'international-trade-sanctions.zip' -p 'healthcare-life-sciences.zip' -p 'environmental-esg.zip'
```

Each report's folder holds `output/` (the report), `scores.json` (the grade) and `blackboard_final.json` (the saved notes).

To read the code, for [CAUSE.md](CAUSE.md):

```bash
gh repo clone dl1683/irys-stateful-swarms refs/irys-stateful-swarms -- --depth 1
git -C refs/irys-stateful-swarms rev-parse HEAD
# df4904836f9132288ecc110192798d59ab00f943
sed -n '118,136p' refs/irys-stateful-swarms/src/swarm/state_conversion.py
```

Don't run the system. A run needs model keys and money, and the study needs neither.

## 3. Optional

### CUAD

[github.com/TheAtticusProject/cuad](https://github.com/TheAtticusProject/cuad), CC BY 4.0, 510 contracts with marked clauses. For measuring the search. The licence is on [the Atticus Project's page](https://www.atticusprojectai.org/cuad), not in the repo.

```bash
gh repo clone TheAtticusProject/cuad refs/cuad -- --depth 1
mkdir -p refs/cuad-data && unzip -q -n refs/cuad/data.zip -d refs/cuad-data
uv run python scripts/search_recall.py refs/cuad-data/CUADv1.json
```

### Code worth reading

| Repo | Command | Read | Use it for |
|---|---|---|---|
| [bm25s](https://github.com/xhluca/bm25s), MIT, `b77871a` | `gh repo clone xhluca/bm25s refs/bm25s -- --depth 1` | `bm25s/scoring.py` | Checking the score formula. Installed as 0.3.18 |
| [python-docx](https://github.com/python-openxml/python-docx), MIT, `e454546` | `gh repo clone python-openxml/python-docx refs/python-docx -- --depth 1` | `src/docx/text/paragraph.py` | Why tracked insertions go missing. In the tests only |
| [OpenVEX spec](https://github.com/openvex/spec), CC0, `93139bd` | `gh repo clone openvex/spec refs/openvex-spec -- --depth 1` | `OPENVEX-SPEC.md`, "justification" | The rule the receipt copies |
| [LegalHallulens](https://github.com/lalitdv9/LegalHallulens), Apache-2.0, `8990d66` | `gh repo clone lalitdv9/LegalHallulens refs/legalhallulens -- --depth 1` | `README.md`, `Notebooks/` | The code behind the paper. Read, not used |
| [Lucubra](https://github.com/guglxni/lucubra), Apache-2.0, `a535471` | `gh repo clone guglxni/lucubra refs/lucubra -- --depth 1` | `src/audit/` | Signing a receipt, if there is ever time |
| [Citator](https://github.com/rohanjain1648/citator), MIT, `538bc52` | `gh repo clone rohanjain1648/citator refs/citator -- --depth 1` | `README.md`, "Import audit" | Prior work to credit |
| [Lacuna](https://github.com/demonjd2026-afk/lacuna), MIT, `958a2d0` | `gh repo clone demonjd2026-afk/lacuna refs/lacuna -- --depth 1` | `README.md` | Prior work to credit |
| [halfread](https://github.com/AdityaKuranjekar/halfread), MIT | `gh repo clone AdityaKuranjekar/halfread refs/halfread -- --depth 1` | `README.md`, `patches/` | Prior work to credit |
| [Kasauti](https://github.com/vj-io/kasauti-ai) | `gh repo clone vj-io/kasauti-ai refs/kasauti -- --depth 1` | `README.md`, `upstream-pr/` | Prior work to credit |

Also used, only as packages: [PyStemmer](https://github.com/snowballstem/pystemmer), [typst-py](https://github.com/messense/typst-py), lxml, numpy, openpyxl, pytest.

### All of them at once

```bash
while read -r repo dir; do
  [ -d "refs/$dir" ] || gh repo clone "$repo" "refs/$dir" -- --depth 1 < /dev/null
done <<'LIST'
dl1683/irys-stateful-swarms irys-stateful-swarms
TheAtticusProject/cuad cuad
xhluca/bm25s bm25s
python-openxml/python-docx python-docx
openvex/spec openvex-spec
lalitdv9/LegalHallulens legalhallulens
guglxni/lucubra lucubra
rohanjain1648/citator citator
demonjd2026-afk/lacuna lacuna
AdityaKuranjekar/halfread halfread
vj-io/kasauti-ai kasauti
LIST
```

## 4. How the pieces connect

```
harvey-labs v1.0 documents ──► reading.py ──┐
                                            ├──► search.py ──► marking page ──► stats.py ──► PDF
Irys release v2.0 reports  ──► claims.py ───┘        ▲
Irys release v2.0 notes    ──► board.py  (where an error began)
bm25s + PyStemmer          ──► search.py (scores and word endings)
CUAD                       ──► scripts/search_recall.py (how good the search is)
OpenVEX, 2608.04591        ──► receipt.py (the idea, no code)
typst-py                   ──► paper.py
```

Nothing is copied into `src/` from another repo. `examples/` holds files from two, with their licences in [NOTICE.md](../NOTICE.md).

## 5. Has a repo moved since?

```bash
gh api repos/harveyai/harvey-labs/commits/v1.0 --jq .sha
gh api repos/dl1683/irys-stateful-swarms/commits/HEAD --jq .sha
gh api repos/rohanjain1648/citator/commits/HEAD --jq .sha
```

Look at Citator, Lacuna, halfread and Kasauti once more on the day you publish. If they changed, read the change before you say what is new.

## What was run here, and what wasn't

| Command | Status |
|---|---|
| Clones | Run with `git clone` and the same options. All worked. `gh repo clone` passes them on to git, but `gh` wasn't signed in for other people's repos here, so its form wasn't run |
| `sparse-checkout` on harvey-labs | Run. 19 MB with one task's documents |
| CUAD unpack and `search_recall.py` | Run |
| `gh release download`, `verify`, `unzip`, `frame` on the real files | **Not run.** The release files couldn't be reached from here. Sizes and checksums come from the release page |
| Section 5 | Not run with `gh`. The commits were checked with `git ls-remote` |
