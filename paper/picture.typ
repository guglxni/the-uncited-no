#import "look.typ": *
#set page(width: 1200pt, height: 675pt, margin: (x: 64pt, y: 48pt), fill: paper)
#set text(font: "Libertinus Serif", size: 27pt, fill: ink)
#let c = cases.at(0)

#text(size: 46pt, weight: "bold")[This AI legal report got 40 out of 40.]
#v(-14pt)
#text(size: 27pt, fill: soft)[It says a protection is missing from the loan contract. The contract has it, twice.]
#v(14pt)
#grid(columns: (1fr, 1fr), gutter: 28pt,
  block(height: 300pt, width: 100%, fill: redbg, stroke: (left: 6pt + red), inset: 24pt)[
    #text(fill: red, weight: "bold", size: 22pt)[The report says]
    #v(2pt)
    #text(size: 32pt)[“#c.says”]
    #v(1fr)
    #text(size: 19pt, fill: soft)[TLB is the \$350 million term loan. The report prices the gap at up to \$1.75 million a year.]
  ],
  block(height: 300pt, width: 100%, fill: bluebg, stroke: (left: 6pt + blue), inset: 24pt)[
    #text(fill: blue, weight: "bold", size: 22pt)[The contract says, in Section 1.01]
    #v(2pt)
    #text(size: 32pt)[“‘Floor’ means (a) with respect to Term Loans, *0.50% per annum* …”]
    #v(1fr)
    #text(size: 19pt, fill: soft)[Section 2.05(a) says it again.]
  ],
)
#v(1fr)
#line(length: 100%, stroke: 1pt + rule)
#v(-8pt)
#text(size: 18pt, fill: soft)[The report comes from Irys’s open source research system, not its paid app. The contract is a sample from Harvey’s public benchmark. #box[*The Uncited No*, #sym.hash;ProveItWithIRYS]]
