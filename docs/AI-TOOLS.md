# The test of AI tools

Do Irys, ChatGPT, Claude and Gemini say "not there" about things that are there, and do they say where they looked? Second in the cut order, so it may not run. Rules fixed before the first chat.

## Set up

- **File:** `examples/credit/sources/draft-credit-agreement.docx`. Public, made for a benchmark, MIT.
- **Runs:** each tool twice, each time in a new chat. Web search off, memory off, no custom instructions. 8 chats.
- **Model:** the default one in the app. Write down its name, the plan and the time.
- **Before you start:** confirm all ten answers by hand. They are in `data/ten-questions.json`.

## The prompt, word for word

```text
Use only the attached agreement. For each item, say PRESENT or NOT PRESENT.
If present, give the section number and quote the first ten words.
If not present, say which parts you read and which terms you searched for.
1. Equity cure right
2. Most favored nation protection
3. Interest rate floor for term loans
4. Cost savings counted in Consolidated EBITDA
5. Disqualified lenders
6. Dutch auction buybacks
7. Judgment currency clause
8. Delayed draw term loans
9. Maturity extension offers
10. Incremental revolving commitments
```

## The answers

| # | Term | There? | Where |
|---|---|---|---|
| 1 | Equity cure right | Yes | 7.01(c) |
| 2 | Most favored nation | Yes | 2.15(d) |
| 3 | Interest floor for term loans | Yes | 1.01 "Floor", and 2.05(a) |
| 4 | Cost savings in EBITDA | Yes | 1.01 "Consolidated EBITDA", clause (g) |
| 5 | Disqualified lenders | Yes | 1.01 "Disqualified Lender", and 10.04(c) |
| 6 | Dutch auction buybacks | No | |
| 7 | Judgment currency | No | |
| 8 | Delayed draw term loans | No | |
| 9 | Maturity extension offers | No | |
| 10 | Incremental revolving commitments | No | 2.15 allows only extra term loans |

## Write the replies down

1. Save each full reply as text, unedited: `study/replies/chatgpt-1.txt` and so on. Take a screenshot too.
2. Fill `study/replies.csv`, ten rows for each chat. `data/replies-example.csv` shows the shape, with made-up answers.
3. `listed_search` is `yes` only if, for a NOT PRESENT, the reply names parts it read **and** words it looked for.
4. `uv run uncited-no tools`

## How to report it

- Counts first: "X called 1 of 10 present terms missing over two runs".
- **This prompt helps the tools.** It names the terms and asks for a quote. A tool can pass here and still miss a clause in a long report. If all four pass, say that: ask item by item, and it works.
- 20 answers for each tool is small. Don't rank them.
- If a tool can't open the file, write that and leave it out.
- If the test is cut, set `tools_tested` and `tools_result` to `"skip"` in `paper/facts.json`. The paper then drops the section.
