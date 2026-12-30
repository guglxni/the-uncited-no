@AGENTS.md

## Only for Claude Code

- Rules with a `paths:` line in `.claude/rules/` load when you touch those files. Follow them there.
- Use a skill when its job comes up: `/run-study`, `/change-search`, `/build-paper`, `/ship-check`.
- Big files: read `docs/INDEX.md` and open only what the job needs. Don't read `examples/*/notes.json` or `study/claims.json` whole. Use `uv run uncited-no notes` or `check --json`.
- The marking page is for Aaryan. You can start it (`uv run uncited-no mark --no-open`, in the background) but don't answer in it.
- If something here clashes with what Aaryan just asked, follow Aaryan, except on "Never" 1 and 2. For those, say what would become untrue in the paper.
