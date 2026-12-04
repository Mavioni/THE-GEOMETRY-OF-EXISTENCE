# The Checks

*"Every figure here was recomputed for this edition, and every number is correct."* (The Geometry of Form, p. 196)

This folder holds one program, [`verify_all.py`](verify_all.py). It does two things:

1. **It recomputes the mathematics** of the Summit from the definitions the book prints: balanced ternary, the arithmetic of "both must pass", the repeated prisoner's dilemma, the Kamea of the Sun, rose curves, and the 240 roots of E8.
2. **It checks what the book says about itself**, reading the chapter pages in [`book/`](../book/README.md): a Law and at most six Teachings in every chapter, the ten steps in order with the marks they carry, a grade on every finding, a named source for every Tale, every citation listed in the Sources, and the rules of the Ninety-Day Trial.

## Run it yourself

You need [Python 3](https://www.python.org/downloads/) and nothing else: the program uses only Python's standard library.

```sh
python3 checks/verify_all.py         # run every check
python3 checks/verify_all.py -v      # also show the computed values
python3 checks/verify_all.py -k e8   # run only the checks whose name contains "e8"
```

The same checks run automatically on GitHub every time the repository changes; the badge on the front page shows the latest result. The [website](https://mavioni.github.io/THE-GEOMETRY-OF-EXISTENCE/checks/) shows the output of the last run.

## What the results mean

| Result | Meaning |
|---|---|
| **pass** | The book's claim holds. |
| **open** | The check found an error in the edition that is already listed in [Corrections for the Next Edition](../edition/corrections.md). It stays open until a corrected edition fixes it. |
| **FAIL** | A new error, in the book or in this repository. Please report it (below). |
| **not run** | There is nothing to recompute: the statement is a measurement reported by its authors. Never counted as passed. |

## What is checked

| The book says | Where | Checked how |
|---|---|---|
| 37 = 1101, 111 = 11010, −5 = T11 in balanced ternary, and every whole number has exactly one such spelling | II. The Trit, p. 196 | converts each number both ways; enumerates all 59,049 ten-digit spellings |
| base 3 is the most economical whole-number base for large numbers, a little over five percent cheaper than base 2 | II, p. 197 | computes b / ln b; and finds ternary cheaper for only 362 of the numbers 1 to 999, which is why "for large numbers" matters |
| with honesty 0.9 and kindness 0.2, the three ANDs give 0.20, 0.18 and 0.10, the average 0.55, and no AND exceeds its weakest input | III, p. 197; The Kept Middle | exact fractions, and a full 0.01 grid |
| tit-for-tat holds off the steady defector when w ≥ 1/2 and the alternator when w ≥ 2/3; always-cooperate drifts in; past a quarter of the community (at w = 2/3) always-defect out-earns tit-for-tat | V, p. 198 | simulates the repeated game and checks each threshold exactly |
| the Kamea of the Sun: every line 111, the whole 666, its 18 pairs set symmetrically, and no six-by-six square can set every pair across its centre | VII, pp. 199–200 | reads the square from the book; the last statement is proved by a parity argument written out in the program |
| a rose compound keeps the order its stems share and never gains more; 58 of 66 pairs share no factor | VIII, p. 200 | tests the rotations of all 66 compounds |
| the 240 roots of E8 fall into eight rings of thirty in the Coxeter plane, one at 0.618 of the outermost | IX, p. 201 | builds the roots and the Coxeter element, projects, and measures the rings |
| 26 Laws, at most six Teachings each, ten steps, four marks, every finding graded | How to Carry This Book, pp. 8–9 | reads every chapter |
| every citation [Author Year] is among the 268 Sources, each with a grade and a link | Sources, pp. 224–244 | matches all 335 citations |
| the Trial's rule passes by chance about one time in twenty | The Ninety-Day Trial, p. 217 | lists all 720 orders of six weeks: 36 pass |

## If a check fails

That is an error in the book or in this repository, and the book asks to be told. Open an issue with the form **A check failed** and paste the output of `python3 checks/verify_all.py -v`.
