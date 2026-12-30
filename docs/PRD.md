# Product requirements

## The user and the job

**Main user:** someone who signs or approves contracts and got a report from an AI. A contract manager, a junior lawyer, a founder.

> When a report tells me something is missing from a contract, I want to see where it could be, so that I don't act on a wrong "no".

**Second user:** a team that builds document AI, Irys first. They want the "no" to carry evidence before it reaches a customer.

**Third user:** a reader of the paper who wants to check one claim in a minute.

## What they do today

They search the PDF for the word the report used. If the contract uses another word, they find nothing, and the wrong "no" looks confirmed. Or they don't check at all.

## The product, in three parts

| Part | For | Done when |
|---|---|---|
| **`check`**: every "missing" in a report, with the ten closest lines | Main user | A person can judge one claim in about two minutes |
| **`receipt`**: what was asked, read, searched and found, for one term | Builders | It never says "missing". It says held, not found, or not found in the parts read |
| **The paper**: the finding, the cause, the repair, the limits | Everyone | Every number has a file behind it |

And one tool for the study itself: a **marking page** on the computer, where a person reads and decides.

## The first minute

1. `git clone`, `uv sync`.
2. `uv run uncited-no check examples/credit/report examples/credit/sources`.
3. The interest floor claim is on the screen with the contract's own definition three lines below it.

No account, key, upload or download. That is on purpose: a stranger must be able to see the finding before they trust the paper.

## In scope

- Word, Excel, PowerPoint, mail, text and CSV files, in English.
- Tracked changes: inserted text counts as part of the draft, deleted text doesn't.
- Files that can't be read are named.
- Runs offline, with no model.

## Out of scope for Jan 1

| Not now | Why |
|---|---|
| PDF files | The study has none that matter, and reading PDFs well is a project of its own |
| A website | Uploading contracts to a stranger's site is what a careful user refuses to do |
| An AI that decides | The best judge in the Fox paper caught 36.9% of flawed notes. A person decides |
| A signed receipt with Lucubra's code | First thing to cut in the plan. Lucubra signs in TypeScript, this is Python, and nobody needs the signature to judge the finding |
| A pull request to Irys | Suggest the change first. The team decides |

## How we know it worked

**The product**

| Measure | Goal | Now |
|---|---|---|
| Known false claims stopped by the receipt | 5 of 5 | 5 of 5 |
| Terms that are really absent, held up without need | At most 1 of 20 | 0 of 20 |
| A clause that is there, among the first ten lines, on contracts it wasn't tuned for | 80% or more | 83.2% (81.6 to 84.7) |
| Time to check a report | Seconds | Under 5 seconds for each example |

**The study:** claims with a verdict, the rate with its range, and how many answers changed in the second look. No goal for the rate. A goal there would be a reason to cheat.

**The reach:** three people outside the project run it on their own report, and one reply from Irys or Harvey. Report what happened, with the time you counted.

## Later, if it proves useful

1. The receipt inside Irys's open source system: a note of type "gap" must carry one, or it stays an open question.
2. A Word add-in that marks each "missing" in a report.
3. PDF reading, with the pages it couldn't read named on the receipt.
