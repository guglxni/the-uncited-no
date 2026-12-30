# Design

Three things get looked at: the marking page, the post picture and the PDF. They share one idea: **what the report says on the left, in red. What the document says on the right, in blue.** Anyone who has seen one can read the others.

## Colours

| Name | Light | Dark (page only) | Used for |
|---|---|---|---|
| paper | `#fbfaf7` | `#191816` | Background |
| ink | `#1c1b19` | `#eeeae2` | Text |
| soft | `#625e57` | `#a8a297` | Places, notes |
| rule | `#d9d4ca` | `#3b3832` | Thin lines |
| red, red ground | `#a3271f`, `#fbe9e6` | `#ff9a8f`, `#3a201d` | What the report says |
| blue, blue ground | `#1f4f8f`, `#e8eff8` | `#9cc3f5`, `#1d2a3a` | What the document says |
| mark | `#ffe58a` | `#6b5a14` | Matching words on the page |

Red and blue never carry the meaning alone. The words "The report says" and "The contract says" are always there, so it works in black and white and for someone who can't tell the two apart.

They are set in two places: the top of `src/uncited_no/marking.html` and `paper/look.typ`. Change both.

## Type

- **Page:** the computer's own font for the controls, Georgia for the claim, because it is a quotation.
- **PDF and picture:** Libertinus Serif, which comes with Typst. Nothing to install.
- PDF: 10.5 pt text, 14.5 pt headings, 25 pt title, A4.

## The marking page

One claim at a time. It has to stay easy after the hundredth.

| Left: decide | Right: look |
|---|---|
| The sentence, large | Ten closest lines, matching words marked |
| The text around it | Three lines from the other files |
| The term, in your words | What else the report says about it |
| Five answers, keys 1 to 5 | A search box: this document, all, or the report |
| More questions, only after "No, it's there" | |

- **Keys:** `1` missing, `2` it's there, `3` unclear, `4` not a claim, `5` same term again. `Enter` saves and goes on.
- **Click a line** to use it as the proof. Its place fills in by itself.
- **Every save goes to disk at once.** Close the tab whenever you like. It opens at the first claim without an answer.
- **No score on screen.** Seeing the count would pull at the next answer.
- **No suggestion from the tool.** It says "closest lines", never "probably false".
- In the second look the first answers are hidden, and the page says so.
- On a narrow screen the right side moves under the left.

## Words on the page

| Say | Not |
|---|---|
| "No, it's there" | "Hallucination" |
| "Copy the line that proves it wrong." | "Error: field required" |
| "Not read: annex.pdf (.pdf files can't be read by this tool)" | Nothing at all |

## The post picture

2400 by 1350 pixels, wide. `uv run uncited-no paper picture`

1. "This AI legal report got 40 out of 40."
2. "It says a protection is missing from the loan contract. The contract has it, twice."
3. Red: the report's sentence. Blue: the contract's sentence, with "0.50% per annum" in bold.
4. At the foot: open source research system, not the paid app, a sample contract, and the hashtag.

It has to make sense to someone who has never heard of a floor. So it says "a protection", and it doesn't say whose.

**Alt text for the post:** "Two boxes. Left, the AI report: 'The draft Credit Agreement omits the agreed 0.50% SOFR floor.' Right, the contract, Section 1.01: 'Floor means, with respect to Term Loans, 0.50% per annum.' The report was graded 40 out of 40."

## The PDF

About three pages. The form says "up to 5 MB", not how long. Order: the finding, why a full score doesn't help, the five cases, the count, the cause, the repair, the AI tools, what others found first, limits, AI use.

- The first half page must be enough on its own: title, both boxes, the finding, what to do about it.
- Tables have lines between rows only, and no row breaks across pages.
- A gap shows in red in the draft, and the real build refuses it.
