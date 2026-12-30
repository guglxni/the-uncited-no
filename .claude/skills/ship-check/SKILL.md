---
name: ship-check
description: Check everything before a push, a post or a submission. Use before the repo goes public, before the LinkedIn post, before writing to Irys and before either contest form is sent.
---

# Before anything goes out

You check. **Aaryan says yes and does the sending,** one yes per step.

## Before a push

```bash
uv run pytest
uv run uncited-no repair-test
git status --short
git ls-files | grep -E "^(planning|refs|release)/|\.env" ; echo "nothing above this line is right"
git grep -nIE "(sk-|ghp_|github_pat_|AKIA)[A-Za-z0-9_]{8,}" ; echo "nothing above this line is right"
git grep -nIE "[a-z0-9._-]+@[a-z0-9.-]+\.[a-z]{2,}" -- ':!examples' ':!study' ':!uv.lock' ; echo "no private address above"
```

`examples/` and `study/` hold made-up people from the benchmark. Their addresses are fine, and so is `a@example.com` in a test.

## Before the post or the form

1. Every number in the PDF, the post and the form is in `study/results.json`. Go through them one by one.
2. "Irys's open source research system, not its paid app" is in the PDF and the post.
3. Citator, Lacuna and the three papers are credited.
4. Two cases contradict themselves and two were copied from a spreadsheet: the PDF says so.
5. Repo, PDF and post open in a private window.
6. The post has **#ProveItWithIRYS**.
7. Irys was told before the post, and `told_irys` has that date.
8. The form's terms are read. Accepting them is Aaryan's.

Say what failed, then what passed.
