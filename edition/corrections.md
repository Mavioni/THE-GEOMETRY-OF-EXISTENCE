# Corrections for the Next Edition

*"Each edition of this book will publish what changed and why."* (The errata promise)

Errors found in **the Evolved Edition** (December 2026) while it was turned into the pages of this repository. The book's text in [`book/`](../book/README.md) is cut from the PDF exactly as printed, so these errors appear there too until a corrected PDF replaces the edition. Found something else? Use the form **[A correction to the text](https://github.com/Mavioni/THE-GEOMETRY-OF-EXISTENCE/issues/new/choose)**.

| # | Where | What the edition prints | The correction | How it was found |
|---|---|---|---|---|
| 1 | Chapter 22, Teaching **22.3** (p. 155) | *Let others inform your temperature; never let them set it. Whoever can provoke you can steer you.* These are the last two sentences of Teaching **12.1** (chapter 12, p. 94), word for word. | Replace 22.3 with a teaching of its own, or point to 12.1. The Errata of the Evolution say the first edition's duplicates were removed; this one was carried into both chapters. | [`checks/verify_all.py`](../checks/README.md), *no two Teachings repeat each other* (reported as **open**) |
| 2 | Chapter 1, the Practice (p. 28), and chapter 5, the Practice (p. 54) | The blanks the reader fills in are missing: *"Today is for , and I will serve it by ."* and *"Next week, what matters most is , and the first step is ."* (chapter 1); *"Today I did , and it served , …"* (chapter 5). Six blanks in all. | Print the blanks, for example *Today is for \_\_\_\_\_\_, and I will serve it by \_\_\_\_\_\_.* | Reading the extracted text; the rendered page shows no blank either |
| 3 | Sources (pp. 224–244) | Fifteen entries read *"Grade per evidence ledger."* instead of a grade: Aronson & Mills 1959; Barrett et al. 2019; Baumeister et al. 2003; Black et al. 2020; Cialdini & Goldstein 2004; Curry et al. 2018; Dechêne et al. 2010; Farias et al. 2020; Gauchou, Rensink & Fels 2012; Goyal et al. 2014; Kuhn, Amlani & Rensink 2008; Palmer et al. 2024; Thompson et al. 2019; Twomey & Kroneisen 2021; Wood et al. 2020. The Colophon names "a graded ledger of the psychological evidence" as the audit's working document, but it is not printed in the book, so a reader cannot look the grade up. | Give each entry its grade (the text usually states it where the source is cited), as the other 253 entries do. | Checking every Sources entry for a grade |
| 4 | The Geometry of Form, II. The Trit (p. 196) | The table of 37, 111 and −5 prints the digits without the place values above them. | Restore the header row: 81 · 27 · 9 · 3 · 1. | Recomputing the table in the checks |

Everything else the checks test holds: 26 Laws, 156 Teachings numbered by chapter, ten steps in every chapter with the marks they carry, 315 graded findings, a source named for every Tale, 335 citations all listed in Sources with a link, the Trial's one-in-twenty rule, and every number at the Summit.

---

<p align="center"><a href="README.md">The Edition</a> &nbsp;·&nbsp; <a href="audit-2026-12-02.md">The audit of the first edition</a> &nbsp;·&nbsp; <a href="../checks/README.md">The checks</a></p>
