# Proposal

## In one line

When an AI says a contract lacks something, make it show where it looked.

## The problem

A lawyer asks an AI to compare a loan draft with the agreed terms. The report comes back: "The draft omits the agreed 0.50% SOFR floor." The lawyer opens a negotiation about it, or bills an hour to add a clause. The clause was in the definitions all along.

An error like that is hard to see, for one reason. **A "yes" comes with a line you can click. A "no" comes with nothing.** So people check the yes and trust the no.

Grading doesn't help. In Harvey's public benchmark, an AI judge reads the report and a list of points to look for. It never opens the contract. The report above got 40 out of 40.

## What we do

1. **Show it.** Five cases in two public reports, quote beside quote.
2. **Count it.** Draw full-score reports at random, take up to four "missing" claims from each, and check them against the documents by hand.
3. **Explain it.** The lines of code that let a "no" through without a source.
4. **Fix it.** A rule, no "missing" without a search receipt, and a free tool that makes the receipt.

## What is new, and what isn't

| Already known | By |
|---|---|
| Models miss clauses that are there | [LegalHalluLens](https://arxiv.org/abs/2606.18021): 4.5% to 18.0%, four models |
| AI judges are weak on what is left out | [Fox and others](https://arxiv.org/abs/2608.31016) |
| Models treat partial reading as complete | [Min and others](https://arxiv.org/abs/2608.04591) |
| Passing legal reports can hold serious errors | [Artificial Analysis](https://artificialanalysis.ai/articles/harvey-lab-aa-v1-1): over 60% of otherwise passing results |
| Irys's saved notes for this same credit agreement hold wrong "missing" notes | [Citator](https://github.com/rohanjain1648/citator): 10 of 20 hand-checked notes contradict the document, and it says most of those call something missing that is there |
| You can't quote a sentence that doesn't exist | [Lacuna](https://github.com/demonjd2026-afk/lacuna) |
| "Not found" can mean that the AI never got the page, or searched the wrong word | [halfread](https://github.com/AdityaKuranjekar/halfread), with a tool that looks again and a fix merged into Irys's code |
| Irys's index takes contents lines for sections, and readers then make things up | [Kasauti](https://github.com/vj-io/kasauti-ai) |

**Ours:** following the error out of the notes and into finished reports that got full marks, counting it there, keeping "wrong throughout" apart from "contradicts itself", tracing where each began, showing that Irys's lookup could not have returned any of the five terms, and a receipt that code fills in, not a model.

If someone shows an earlier count of the same thing, credit it and change this page.

## Why Aaryan

[Lucubra](https://github.com/guglxni/lucubra) checks security alerts. Each time it says "not affected", it signs a reason, because the security field asks for one. The [OpenVEX](https://github.com/openvex/spec) format has it as a "must". Contract AI has no such rule. This project carries that rule over.

## What could go wrong

| Risk | What we do |
|---|---|
| Few or no new false claims in the sample | That is a finding. The paper then says "rare, costly, invisible to the grader" |
| Fewer than 40 reports qualify, or fewer than 20 | Spare areas are fixed in order. If still too few, take all and say so |
| "The reader would notice" | Two of the five also have the right answer in the report. They are counted apart and never added |
| "You aren't a lawyer" | The paper says so. A false claim needs the exact line from the document, so anyone can check |
| "You are attacking the host" | Irys publishes its own failures. Tell them first, lead with the repair, and praise what they published |
| The search misses a line | Then a false claim is counted as true. The count can be too low, not too high |
