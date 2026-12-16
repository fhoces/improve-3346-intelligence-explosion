# Row 3346: re-estimating phi in "Are we approaching an intelligence explosion?"

Alex Imas and Luis Garicano estimate a research production function (Jones 1995) on the capability scores (AECI) of
Anthropic models and on Anthropic's research inputs, and report phi, the parameter that says whether ideas get harder
to find, in Table F1 of their online appendix (13 November 2026). They published no code and no data. This folder
holds code written from the appendix, the public inputs it reads, and the comparison with the published values.

## Scripts (run from this folder, in this order)

- `code/digitize.py`: reads the 21 model markers off METR's public chart (`inputs/aeci-main.png`), calibrated on the
  axis tick strokes, and writes `inputs/aeci_points.csv` (name, date, score, filled or hollow). The 16 filled markers
  are the frontier observations the authors use.
- `code/inputs.py`: daily input series as annual rates: R&D spending from the appendix table, technical employment
  from the Appendix B anchors, and the computing proxy of the composite. Run alone, it prints the input checks.
- `code/fit.py [--boot N]`: the nonlinear least squares fits of appendix F (Table F1, the six-point and ten-point fits,
  the break model) and, with `--boot 999`, the wild bootstrap. Writes `out/table_f1.csv`, `out/extra.csv`,
  `out/bootstrap.csv`, `out/fit_log.txt`.
- `code/sensitivity.py`: the composite with the technical payroll scaled by 0 to 1.5 (diagnostics only), to
  `out/diagnostics.csv`.

Python 3 with numpy, scipy, pandas and Pillow. Running time: seconds (the bootstrap about five seconds).

## Inputs and how to get them

| File | What | Source |
|---|---|---|
| `inputs/aeci-main.png` | METR's chart of AECI scores by date (that the authors digitized this chart is an inference) | https://metr.org/assets/images/ai-rd-acceleration-assessment/aeci-main.png (public, fetched by script) |
| `inputs/tomdash-personnel.json` | company cash pay and equity compensation by period, annualized | METR/tom-dashboard on GitHub, commit 6d9c286f (public, secondary; checked against the S-1 and S-1/A on 16 December 2026, within 2 percent: `out/s1_check.tsv`) |
| R&D by period | typed in `code/inputs.py` | Appendix A table of the authors (printed page 11), from S-1 Note 8 |
| employment anchors | typed in `code/inputs.py` | Appendix B (printed page 11) |

`inputs/SOURCES.txt` gives the address and sha256 of every fetched file. Download them into `inputs/` before running.
The S-1 filings on sec.gov refuse scripts; the project lead read them in a browser on 16 December 2026, and every R&D
amount the appendix prints matches the filing (`out/s1_check.tsv`).

## Switches

- `fit.py --boot N`: number of bootstrap draws (0 skips it).
- Series kinds in `fit.py`: `rd`, `rd_lag` (183 days earlier), `tech`, `comp`, `comp:<payroll scale>`.

## Results

`out/checks.txt` lists every comparison with the authors. All seven rows of Table F1 are reproduced to the printed
digits or within 0.007 in phi; the decisive value, the composite at lambda 0.75, is 0.847 against 0.84 (within 4
percent; it rounds to 0.85, so it misses under a rule of rounding to the printed digits). Every choice the appendix does not settle is in `out/choices.tsv`.
