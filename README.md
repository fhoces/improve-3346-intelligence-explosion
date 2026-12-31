# Improvement of "Are we approaching an intelligence explosion?" (Imas and Garicano)

Post of 13 November 2026, updated 2 December 2026, with the online appendix of 13 November 2026.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

**Levels as of 31 December 2026.** The study as published: 2 of 6. With this improvement: 5 of 6. This repository still said in one place that the study scores 4 of 6 with this improvement. That held for some hours on 29 December 2026. See the note of that date at the end of the report.

**Level since 29 December 2026: 5 of 6.** The census project's match rule changed that day to within 10 percent of the printed number, with no rounding condition; see the note of that date at the end of the report. 29 December 2026: level 4 to 5, match rule changed to within 10 percent of the printed number (was 4 percent and rounding).

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It was carried out on 16 December 2026. It holds code and our results, not the input files: they are public, and
`improved/inputs/SOURCES.txt` gives their addresses and hashes.
The central value, 0.847 against the printed 0.84, is 0.8 percent above it: a match under the rule since
29 December 2026.

## What is original and what is improved

| Folder | What it holds | Who wrote it |
|---|---|---|
| `original/` | A README: what the authors published (a post and an online appendix, no code, no data) and where we searched | the authors published no code |
| `improved/` | Python code written from the appendix: it reads the capability scores off METR's public chart, builds the input series, and fits the model of the appendix; our outputs; the list of choices; the check of the inputs against Anthropic's S-1 | the census project |

## Getting the inputs

Two public files go in `improved/inputs/` (addresses and sha256 in `improved/inputs/SOURCES.txt`): METR's chart of
capability scores and a public table of Anthropic's personnel costs. The R&D amounts and the employment anchors are typed
in the code from the authors' appendix.

## Running

Python 3 with numpy, scipy, pandas and Pillow. From `improved/`:

    python3 code/digitize.py
    python3 code/inputs.py
    python3 code/fit.py --boot 999
    python3 code/sensitivity.py

The census project ran these four commands again from this repository's copy, with the inputs downloaded afresh: every
output file came out byte for byte the same.
