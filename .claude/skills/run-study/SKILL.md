---
name: run-study
description: Run the study from download to count. Use for getting the release and documents, making the frame, drawing 20 or 40 reports, opening the marking page, the second look, the tally and the receipt test.
---

# Run the study

Read `docs/RULES.md` first. Steps in order. Stop at any step that fails.

1. **Before any data.** `git tag | grep rules-v1`, and the tag must be on GitHub. If it isn't, stop: Aaryan has to say yes to that push. Check that both choices at the top of `docs/RULES.md` are filled in, by Aaryan.
2. **Get the files.** Follow "Download the study files" in `docs/REPOS.md`. Then:
   ```bash
   uv run uncited-no verify release/zips
   ```
   Every line must say `ok`. Don't use a file that says `WRONG`.
3. **List the reports.** `uv run uncited-no frame`. Tell Aaryan how many there are, and whether spare areas were added. Commit `study/frame.csv`.
4. **Draw.** `uv run uncited-no draw -n 20` (or 40). If it prints a `git ... sparse-checkout` command, run it and draw again. Commit `study/sample.csv` and `study/claims.json`.
5. **Mark.** `uv run uncited-no mark`. Aaryan marks. You can explain a legal term when asked. You don't suggest a verdict. Commit `study/marks.csv` at every break.
6. **From 20 to 40.** Only if the choice in RULES.md says so and the time allows. `uv run uncited-no draw -n 40`, then `mark`. The first 20 keep their marks.
7. **Second look.** After a break of an hour: `uv run uncited-no mark --second`.
8. **Count.** `uv run uncited-no tally`. Commit `study/results.json`.
9. **Test the receipt.** Check that names didn't change: `git diff rules-v1 -- data/names.json` prints nothing. Then `uv run uncited-no repair-test study/marks.csv`.

Report: reports drawn, claims with a verdict, wrong throughout with its range, contradicts itself, changes in the second look, and the receipt's two numbers. If none are wrong throughout, say so plainly. That is a result.
