---
name: change-search
description: Change how the checker finds lines or claims. Use for a new name in data/names.json, a missed "missing" sentence, a wrong target file, a file type that can't be read, or any change to search, claims, reading or receipts.
---

# Change the search safely

1. **Has the tag `rules-v1` been pushed?** If yes, a change now can bend the study. Do it only for a real fault, add a dated line under "Changes after rules-v1" in `docs/RULES.md`, and tell Aaryan which reports were already marked. New names wait until after `repair-test study/marks.csv`.
2. **Write the failing test first,** with the sentence or line that went wrong.
3. Make the smallest change that passes it.
4. Run all of these:
   ```bash
   uv run pytest
   uv run uncited-no repair-test          # 5 of 5, and 0 of 20
   uv run uncited-no repair-test --plain  # 4 of 5, and 0 of 20
   ```
5. If CUAD is on this computer, run `uv run python scripts/search_recall.py refs/cuad-data/CUADv1.json`. The first ten should stay at 83% or better. If it falls, say so and don't keep the change without Aaryan's word.
6. Fix the numbers in `docs/math/01-SEARCH.md` or `02-RECEIPTS.md` if they moved.

**Adding a name:** a group in `data/names.json` holds names for **one** thing. A word that also means something else brings noise. "Floor" finds postal addresses, and that was worth it. "Cap" would not be.
