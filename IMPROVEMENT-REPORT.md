# Improvement report: Are we approaching an intelligence explosion?

| | |
|---|---|
| Study | Are we approaching an intelligence explosion? |
| Authors | Alex Imas and Luis Garicano, 2026 |
| Version used | Post of 13 November 2026, updated 2 December 2026, with the online appendix of 13 November 2026 |
| Census score before | 2 of 6: the method is described step by step, but no code or data were published |
| Census score after | 5 of 6 since 29 December 2026 (matches, from processed data or inputs as printed), under the match rule of that date: within 10 percent of the printed number (note of 29 December 2026 below). Before: 4 of 6 since 29 December 2026 (runs, does not match): code written by the census project from the appendix, inputs as printed; the central value, 0.847 against 0.84 in Table F1, is within 4 percent but does not round to the printed digits. Filed at 5 on 16 December 2026 (note of 29 December 2026 below); marks "our code", "capability scores read off METR's public chart", "R&D spending as printed (checked against the S-1)", "payroll split ours" |
| Date | 16 December 2026 |
| Done by | Claude Opus 5.5 (search, plan, code and checks), under the census project's improvement protocol; the S-1 read by the project lead's browser |
| Cost | About 12 dollars at list prices: 7.22 for the implementer (search, plan, code and checks) and about 5 for the coordinating agent (launch, rerun, reading the S-1, filing) |

## Note of 29 December 2026: the level under the full match rule

On 29 December 2026 the project lead ruled that every improvement is scored by the full match rule of the census project: within
4 percent of the printed number in the same direction, and, when the printed number has one or two digits, it must also round to the
printed digits. The rule fixed before this run asked only for the 4 percent band. The central value, 0.847, is 0.8 percent above the
printed 0.84 but rounds to 0.85, so under the full rule it is a miss, and the study moves from 5 to 4 of 6 (the chain runs, the number
does not match). Five of the other six rows of Table F1 round to their printed values; the composite at lambda 0.5 (0.945 against 0.94)
does not. The payroll sensitivity of section 6 keeps the central value between 0.845 and 0.850, all of which round to 0.85. Nothing in
the code or the outputs changed.

## 1. Summary
The post asks whether AI research at a frontier lab is speeding up in a way that points to an intelligence explosion.
Its main output is phi, the parameter of a research production function that says whether ideas get harder to find
(phi below one) or easier (above one). The central estimate is 0.84, for a composite of computing and research staff;
the estimate on R&D spending alone is 0.66 (Table F1 of the online appendix). The authors published no code and no
data. This repository builds the inputs from public sources and fits the model as the appendix describes it. All
seven rows of Table F1 come out within 0.007 of the printed phi: 0.847 for the central value and 0.664 for R&D alone.
The study moved from 2 to 5 of 6 on 16 December 2026; on 29 December 2026, under the full match rule, it was 4 of 6 for some hours, and it is 5 of 6 since (notes of 29 and 31 December 2026).

## 2. What the authors published
A post and an 8-page online appendix with the equations, the estimation steps and the results tables. No code, no
data. See `original/README.md`.

## 3. What was improved
`improved/code/digitize.py` reads the 21 model markers off METR's public chart of capability scores (16 frontier
models, as in the appendix). `inputs.py` turns the R&D amounts and the employment anchors of the appendix into daily
series, and builds the computing proxy of the composite (R&D minus 60 percent of stock compensation minus technical
payroll). `fit.py` fits the integrated path by nonlinear least squares, with the break model and the wild bootstrap of
the appendix. `sensitivity.py` scales the payroll to show how much the central value depends on it.

## 4. How it was checked
- Inputs against the appendix: 16 frontier markers and 5 excluded (16 and 5 in the appendix); three printed scores
  (124.71, 162.34, 178.64 against 124.7, 162.3, 178.6); the two-line trend (15.38 and 29.32 points a year against 15.37
  and 29.30); annualized R&D 3.554 and 21.997 billion dollars (as printed); input growth before and after the break.
- Table F1, phi ours against printed: R&D 0.664 (0.66); R&D at lambda 0.75, 0.782 (0.78); R&D six months earlier 0.823
  (0.82); composite at lambda 1, 0.749 (0.75); composite at lambda 0.75, 0.847 (0.84, the central value); composite at
  lambda 0.5, 0.945 (0.94); technical workforce 0.914 (0.91). The fitted accelerations equal the printed 1.78 to 1.85.
- Bootstrap intervals 0.63 to 0.70 and 0.81 to 0.88, as printed. The break model's multipliers 1.41, 1.65, 1.98 and
  2.26 (printed 1.4, 1.6, 2.0, 2.3).
- The R&D amounts the appendix prints and the personnel costs of the public table were checked against Anthropic's Form
  S-1 and its second amendment, read in a browser: every R&D amount is the same, and the personnel figures are within
  2 percent (`improved/out/s1_check.tsv`).
- The match rule was fixed before any run: the central value within 4 percent of 0.84. It is 0.8 percent above.
- The census project ran the code again from this repository's copy, with the inputs downloaded afresh: the same
  outputs, byte for byte.

## 5. What it does not do
It does not rebuild the post's table of the starting stock of R&D (2 December update), which the appendix does not
document. Two numbers off the main chain miss and are left as found: the prediction with earlier input growth
continued (168.4 against 163.7; the appendix does not define that growth rate) and the slope from the ten later points
(0.0525 against 0.062; the appendix does not say how the first point is treated).

## 6. Choices the appendix does not state
All in `improved/out/choices.tsv`. The ones that matter: the capability scores are read off METR's chart (that the
authors used this chart is an inference: their 16 points and three printed scores match it); the technical payroll is
company cash pay times the technical share of staff; the solver is a least squares fit started from a grid. Scaling the
payroll from 0 to 1.5 times ours moves the central value only between 0.845 and 0.850.

## 7. How to get the data
Two public files (METR's chart and a public table of personnel costs), with addresses and hashes in
`improved/inputs/SOURCES.txt`. The rest is typed from the appendix.

## 8. How to run it
Four commands in the README.

## 9. Files
`original/README.md`: what the authors published. `improved/code/`: the four scripts. `improved/out/`: Table F1, the
other fits, the bootstrap, the payroll diagnostics, the checks, the choices, the search for the authors' files and the
check against the S-1. `improved/inputs/aeci_points.csv`: the scores we read off the chart.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. This report was written under the earlier rule (within 4 percent, and in some cases rounding to the printed digits). Nothing in the code or the outputs changed. 0.847 against the printed 0.84 is 0.8 percent above: a match. The study is back at 5 of 6, its filed level, after the full match rule moved it to 4 earlier on 29 December 2026 (note above).

29 December 2026: level 4 to 5, match rule changed to within 10 percent of the printed number (was 4 percent and rounding).

## Note of 31 December 2026: the level of the study

The levels stated in this repository were compared with the census on this date and corrected. Nothing in the code or the results changed. This repository still said in one place that the study scores 4 of 6 with this improvement. That held for some hours on 29 December 2026.

31 December 2026: as published 2 of 6; with this improvement 5 of 6.
