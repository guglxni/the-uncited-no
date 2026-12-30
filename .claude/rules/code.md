---
paths:
  - "src/**"
  - "scripts/**"
  - "tests/**"
---

# Code

- Python 3.12, standard library first. One job per file, no classes where a function will do.
- Plain names: `beside`, `target`, `draw`. A docstring of one line says what it gives back.
- Same input, same output. Any order that looks random comes from `sample.order(seed, name)`.
- Files from outside are untrusted. Parse XML with `reading._parser()`: no entities, no network. Open zips with `zipfile` in memory and never extract them.
- The marking server listens on 127.0.0.1 only, and puts text on the page with `textContent`, never `innerHTML`.
- Writes to `study/` go through a temporary file and a rename, so a crash can't lose marks.
- A test proves one thing a reader relies on. Prefer the real files in `examples/` to made-up ones.
