// Shared look. See docs/DESIGN.md.
#let ink = rgb("#1c1b19")
#let soft = rgb("#625e57")
#let paper = rgb("#fbfaf7")
#let red = rgb("#a3271f")
#let redbg = rgb("#fbe9e6")
#let blue = rgb("#1f4f8f")
#let bluebg = rgb("#e8eff8")
#let rule = rgb("#d9d4ca")
#let cases = json("/data/cases.json").cases

#let said(body, by) = block(width: 100%, fill: redbg, stroke: (left: 3pt + red), inset: 10pt, breakable: false)[
  #text(fill: red, weight: "bold", size: 0.82em)[#by]\
  #v(-2pt)
  #body
]
#let is(body, by) = block(width: 100%, fill: bluebg, stroke: (left: 3pt + blue), inset: 10pt, breakable: false)[
  #text(fill: blue, weight: "bold", size: 0.82em)[#by]\
  #v(-2pt)
  #body
]
