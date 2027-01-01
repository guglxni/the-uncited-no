#import "look.typ": *
#let facts = json("/paper/facts.json")
#let has = sys.inputs.at("results", default: "no") == "yes"
#let r = if has { json("/study/results.json") } else { none }
#let counted = facts.at("count", default: "") != "not finished"
#let gap(what) = text(fill: red, weight: "bold")[\[#what\]]
#let fact(key, what) = { let v = facts.at(key, default: none); if v == none or v == "" { gap(what) } else [#v] }
// The sentence around these ends with its own full stop.
#let part(key, what) = { let v = facts.at(key, default: none); if v == none or v == "" { gap(what) } else [#v.trim(".", at: end)] }
#let pct(v) = str(calc.round(v * 100, digits: 1)) + "%"
#let share(s) = if s.share == none [none marked] else [#s.x of #s.n, or #pct(s.share)]
#let range-of(s) = if s.share == none [] else [#pct(s.low) to #pct(s.high)]

#set document(title: "The Uncited No", author: facts.author)
#set page(paper: "a4", margin: (x: 22mm, top: 20mm, bottom: 20mm),
  footer: context [#set text(size: 8.5pt, fill: soft); The Uncited No #h(1fr) #counter(page).display("1 of 1", both: true)])
#set text(font: "Libertinus Serif", size: 10.5pt, fill: ink, lang: "en")
#set par(leading: 0.62em, spacing: 0.95em)
#show heading.where(level: 1): it => block(above: 1.5em, below: 0.7em, text(size: 14.5pt, weight: "bold", it.body))
#show heading.where(level: 2): it => block(above: 1.2em, below: 0.6em, text(size: 11.5pt, weight: "bold", it.body))
#show link: it => text(fill: blue, it)
#set table(stroke: (x, y) => (bottom: 0.6pt + rule), inset: (x: 5pt, y: 6pt))
#set table.cell(breakable: false)
#show table.cell.where(y: 0): set text(weight: "bold")

#text(size: 25pt, weight: "bold")[The Uncited No]
#v(-10pt)
#text(size: 14pt, fill: soft)[A legal AI report scored 40 out of 40 and called an interest floor missing that the contract sets]
#v(-2pt)
#text(size: 9.5pt, fill: soft)[#facts.author, #fact("published", "date"). #if counted [Data, code and every verdict] else [Data and code]: #fact("repo", "repo address")]

#let c1 = cases.at(0)
#v(4pt)
#grid(columns: (1fr, 1fr), gutter: 10pt,
  said([“#c1.says”], [The report, passage 47]),
  is([“#c1.line.replace("\"Floor\"", "‘Floor’")”], [The contract, Section 1.01]))

*The finding.* #if sys.inputs.at("finding", default: "") != "" [#sys.inputs.finding] else [#gap("the finding, from the marked sample")]

When AI finds a clause, it can show you the line. When it says a clause is missing, there is no line to show. That makes the claim easy to accept unchecked. The grader in this benchmark can’t catch it either, because it never opens the contract.

*What to do about it.* Ask one question of any “it’s missing”: where did you look? A free check that comes with this paper puts the closest lines of the contract beside every such sentence, so a person can judge in a minute or two.

= Why a full score doesn’t help

Harvey’s Legal Agent Benchmark grades a report with an AI judge and a list of marking points. The judge sees the report and one marking point at a time. Its written prompt has four parts: the task, the report, the title of the point and what to look for. The source documents are not among them.

So a report earns its marks for the right things it says. Nothing takes a mark away for a wrong thing it also says. In the credit agreement task, 40 points were checked and none asks about the floor on the term loan. Two others ask about the cure right and the Most Favored Nation clause. The report passes both, because it describes them correctly in one place. Later it says that both are missing.

= Five cases, line by line

Irys publishes example reports with their grades and saved notes. Harvey publishes the documents behind them. Claude compared the two, and a script checks every quote word for word. The first three cases come from a report on a credit agreement (40 of 40), the last two from a report on merger remedies (56 of 61).

#table(columns: (0.35fr, 1.7fr, 1.9fr, 1.5fr),
  table.header([], [The report calls missing], [The document has it], [Kind, and where the error began]),
  ..cases.map(c => (
    [#c.id],
    [the #c.term],
    [#c.place: “… #c.short …”],
    [#if c.kind == "throughout" [*Wrong throughout.*] else [*Contradicts itself.*] #(misread: "A second look missed the line.", unsourced: "A second look missed it, then a late note with no source repeated that.", copied: "Copied from a wrong spreadsheet in the same folder.").at(c.origin)],
  )).flatten())

*The first is the strongest.* The report never gets it right, it prices the gap at up to \$1.75 million a year, and the contract states the floor twice. Cases 2 and 3 are weaker, since the same report also has the right answer. Cases 4 and 5 are a different fault: a market spreadsheet in the same folder says the buyer criteria are silent, and the report repeated it without opening the criteria.

These reports come from Irys’s open source research system. They say nothing about its paid app.

#if counted [
  = The count

#if has [
  I drew #r.reports full-score reports at random from the release of 2,010, and up to four “missing” claims from each. Each claim was checked against the source document.

  #table(columns: (2.2fr, 1.4fr, 1.4fr),
    [What I counted], [Result], [95% range],
    [Claims wrong throughout. *The headline*], [#share(r.wrong_throughout)], [#range-of(r.wrong_throughout)],
    [Claims that clash with a correct line in the same report], [#share(r.contradicts_itself)], [#range-of(r.contradicts_itself)],
    [Reports with at least one claim wrong throughout], [#share(r.reports_hit)], [#range-of(r.reports_hit)],
  )

  Another #r.true claims were true and #r.unclear were unclear. Unclear claims are never counted as false. #if r.wrong_throughout.x > 0 [Of the claims wrong throughout, #r.material would mislead a reader on something that matters.]
  #if r.at("second_look", default: none) != none [I marked every false or unclear claim and 20 others a second time, with my first answers hidden. The two rounds agreed on #pct(r.second_look.agree) (kappa #calc.round(r.second_look.kappa, digits: 2)).]
] else [
  #gap("The table comes from study/results.json. Run the sample, mark it, then run: uv run uncited-no tally")
]

*How to read the range.* Claims from one report tend to be right or wrong together, so the range is widened for that. It covers full-score review tasks in the areas drawn, and nothing wider.

*Which way it may be off.* The check shows the ten closest lines, and in a test on 510 real contracts it missed a clause that was there about one time in six. I also searched by hand under two other names. Anything both missed is counted as true, so the real rate can be higher than mine.
] else [
  = What isn’t counted yet

  Five cases show that this happens. They don’t show how often. A count was planned: the rules, a random draw of 20 full-score reports from a public release of 2,010, and the 922 sentences in them that may call something missing are all in the repo. A person has to judge each one, and that wasn’t finished by the contest deadline. So this paper gives no rate.
]

= The cause, in the code

*The system had the clause, then went back to check and couldn’t get the page.* Its first readers noted all five terms correctly. The wrong notes in the credit agreement run all came later, and first from workers sent back to look. The system’s own section lookup was run on the same files. Asking for “Section 1.01” returns one line of the contents page. Requests it can’t match return the first 24,000 characters, which end before any of the terms. No request can return any of the five.

The real headings are bold in the converted file, and the index looks only for lines that begin with “Section”. The contents page has those. The run doesn’t save what each worker was shown, so the lookup is tested and its part in each note is inferred.

*Is it still there?* On Dec 31 Irys replaced the engine that wrote these reports. The newest version tested (#raw("101fb30")) keeps the lookup, now for checking a claim against its source, and “Section 1.01” still returns the one line. The new engine itself wasn’t run.

In the engine that wrote the reports, four more things let the mistake through (commit #raw("df49048")):

+ *A note that says “gap” needs no source.* In `state_conversion.py`, a new note without a source is dropped, unless its type is “gap” (lines 125 and 133). A late note about each of cases 2 and 3 came in this way.
+ *“Gap” also means “couldn’t tell”.* Workers are told to use it when they can’t determine something (`worker_dispatch.py`, line 212).
+ *The writer is asked not to state gaps as facts, and does.* The prompt says so twice (`synthesis.py`, lines 1626 and 1642). Nothing checks it.
+ *The right answer was already saved.* In all five cases the system’s own notes held the correct line. Nothing compares a “missing” with them.

= The repair

*First, read bold lines as headings.* On a copy, that one change makes the floor (through Section 2.05), the cure right and the Most Favored Nation clause reachable again.

*Then, no “missing” without a search receipt.* The receipt says what was asked, which files were read, which names were searched, and the closest lines found. If any line uses one of the names, the claim is held until someone reads it. If a file couldn’t be read, the report may only say “not found in the parts read”.

On the five known cases the rule stops all five, and it holds up none of 20 terms that really are absent. That test is easy, because the cases were known when the names were chosen. #if counted [The fair test is the new ones from the sample: #part("new_false_stopped", "how many of the new false claims the receipt stops, such as 5 of 7").] else [The fair test is on new cases, and it hasn’t been run.]

Software security already works this way. In OpenVEX, a statement that a product is “not affected” must give a reason. My own project Lucubra signs one every time. Contract AI has no such rule.

#if facts.tools_result != "skip" [
  = What the AI tools said

  I gave #fact("tools_tested", "tools tested, such as Irys, ChatGPT, Claude and Gemini") the same draft credit agreement and asked about ten terms, five present and five absent, twice each in new chats. #fact("tools_result", "what the replies showed, from: uv run uncited-no tools")
]

= What others found first

- *Citator*, another entry in this contest, hand-checked 20 saved notes from the same credit agreement run. Ten contradict the document, and it says most of those call a term missing that is there. It stops at the notes. This paper follows the claims into finished, graded reports.
- *Lacuna*, also an entry, points out that nobody can quote a sentence that doesn’t exist. It looks for rights that bank card terms leave out.
- *halfread*, also an entry, shows that “not found” can mean the AI never got the page, and offers a tool that looks again. Part of its fix for this lookup was merged into the system on Dec 31.
- *Kasauti*, also an entry, showed that the index takes contents lines for sections, and that readers then make things up. This paper adds what that does to a second look, and to a finished report with full marks.
- *“LLM Judges Verify Presence, Not Absence”* (Fox and others, 2026) shows that AI graders miss what a clinical note leaves out. Listing the facts first and checking each one helps. That is why each “X is missing” here becomes a search for X.
- *“When Absence Is Evidence”* (Min and others, 2026) shows that models treat partial reading as complete. The receipt takes its three fields from there.
- *“LegalHalluLens”* (Yadav and Gurugubelli, 2026) found that four models missed a clause that was there 4.5% to 18.0% of the time, and argues for keeping misses and inventions apart.
- *Artificial Analysis* checks reports on 120 private tasks for invented content. More than 60% of otherwise passing results had a serious error.

= Limits

#if counted [
  - The marks are by #facts.marked_by, at about #fact("minutes_per_claim", "minutes") minutes a claim. A lawyer may judge some differently.
  - Only full-score review tasks were drawn, in a few practice areas, from one system and one run.
] else [
  - Five cases, from two reports by one system. They were found by looking for them, so they say nothing about how common this is.
  - Claude found them and checked them against the documents. No lawyer has reviewed them.
  - The free check shows the ten closest lines. In a test on real contracts it missed a clause that was there about one time in six, and one in four in long contracts.
]
- The documents are samples written for a benchmark, not real deals.
- I told Irys on #fact("told_irys", "date"), before publishing.

= AI tools used, and what worked

#fact("tools_used", "every AI tool used and what for")

*Worked well:* #part("worked_well", "fill in"). *Worked badly:* #part("worked_badly", "fill in").

#if counted [
  Claude found the first five cases, wrote the code and drafted this paper. #if facts.checked_every_claim_myself == true [I judged every claim, the five cases included, against the source document myself.] else [#gap("who checked the claims: set checked_every_claim_myself once it is true")]
]

#v(4pt)
#text(size: 9pt, fill: soft)[Sources: Irys stateful swarms and Harvey LAB, both MIT. Papers: arXiv 2608.31016, 2608.04591, 2606.18021. CUAD contracts, CC BY 4.0. Full list with links in the repo, docs/SOURCES.md.]
