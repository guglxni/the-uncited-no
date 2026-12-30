---
name: build-paper
description: Build the PDF and the post picture, and check them. Use when the study is counted, when paper/facts.json changes, or when Aaryan asks to see the paper.
---

# Build the paper

1. `uv run uncited-no paper pdf`. If it lists gaps, show them to Aaryan as short questions. **Never fill a gap yourself.** To look at the layout meanwhile: `--draft`.
2. If the test of AI tools was cut, Aaryan sets `tools_tested` and `tools_result` to `"skip"` in `paper/facts.json`.
3. Open `out/the-uncited-no.pdf` and look at every page. Check:
   - no red text and no brackets left
   - every number matches `study/results.json`
   - no table splits a row across pages
   - it says which AI tools were used and what worked well (the form asks for this)
   - it is under 5 MB and at most 6 pages
4. `uv run uncited-no paper picture`, and look at it at the size of a phone.
5. If the finding is "none", read the first page again. The headline must not promise more than the count shows.

The sentence of the finding comes from `finding()` in `src/uncited_no/paper.py`, for any result. Use the same sentence in the form and the post.
