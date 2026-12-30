# Reading the wording against the numbers

`paper.py check` has already done what a program can: names, freshness, declared comparisons, typed
numbers, references. This file is the reading it cannot do. You report; you change nothing without
the author.

## Which lines

Every line under "READ AGAIN" in the check's output, with its paragraph, its table and its caption.
Before a final version, the whole paper once.

## What to look for

| In the text | Ask |
|---|---|
| "over X", "more than X" | Is the value strictly above X? Exactly X is "at least" |
| "up to X", "at most X" | Is no value above it? |
| "about X", "nearly X" | Is it within 5%? |
| "higher", "best", "from worst to best" | Does the order hold? Add a `% check:` line so the program watches it from now on |
| "substantial", "modest", "marginal" | Does the size still deserve the word? |
| "significant", "the interval excludes zero" | Does the interval in the hub say so? Add a check such as `% check: LiftLow > 0` |
| "consistently", "in all models" | Is it true of every one? |
| "of N items" | Is it the right total? |
| "because", "due to", "which is why" | Was the cause measured, or is it a guess? |
| "as Figure 2 shows" | Does the figure still show it? |
| a sum, difference or ratio in words | Recompute it. Better, define it in the hub |

## Language and layout

- One spelling, British or American, throughout (`organis/z`, `behaviou/r`, `modell/l`, `colou/r`,
  `analys/z`).
- One form for each model, dataset and system name.
- Every acronym is written out at first use. No sentence starts with a numeral.
- Notes from the check (`~\cite`, `--` in ranges, unused labels) are small fixes. List them together.

## Report

A table: line, quoted text, the number now, the problem, a suggested wording. Then what you did not
read. Say "no issues found" where there are none. Your reading can miss things, so do not call the
wording verified.
