---
name: checker
description: >
  Fact-check an experiment's setup file against the code, the settings and the run stamps, so that a
  paper, report or blog post describes what was really run. Use when the user asks to check, verify
  or audit an experiment ("check E002", "is the setup right"), before a write-up describes an
  experiment, and when an experiment becomes done. In older projects with a DASHBOARD.md it also
  checks the numbers written there.
version: 1.0.0
---

# Setup checker

← `project:experiments` (the setup file), `project:hub` (the stamps) → `darkroom:blog`,
`paper:pipeline` (which describe the setup) · entry point: `project:guide`

It checks **what was run**. Numbers need no check here: the hub builds them from the results. Whether
the paper's wording fits its numbers is `paper:pipeline`. It does not judge the design, and it
reports; it does not fix.

## When

On request, for the experiments named (default: every running or done one). Without being asked:
before a write-up describes an experiment's setup, when an experiment becomes `done`, and after a
rerun or a new row in "Changes during execution". Skip it when `hub/experiments/e004.checks.md` has a
clean check newer than the last run and the last change of the setup file. Announce it in one line.

**Independence.** If this session wrote the setup file, run steps 1 to 3 in a fresh subagent. Give it
this file, the experiment numbers and nothing about what the values should be.

## Steps

1. **List the claims** in `hub/experiments/e004.md`: every table row with a source, every concrete
   value in the text, every arm, every row of "Changes during execution". Done when each is on the list.
2. **Check each claim** at its source, then against **what the run used**, which is stronger: the
   stamp in `hub/runs/` (command, settings, code and input fingerprints, commit), the job's log, a
   settings file saved with the output. Read code and settings at the stamp's commit, not as they are
   now. If the stamp lists `uncommitted` files, that commit does not show the code that ran: say so.
   Also check:
   - every arm in the file has a stamped run, and every stamped run has an arm;
   - item counts, model names, decoding values and seeds match the stamps and logs;
   - a `decision:` source is really implemented by the code;
   - the stamp names every input and code file the run used. One that is missing cannot show up as
     changed, so report it.
3. **Give a verdict:** `verified`, `mismatch`, `stale` (true of an earlier run) or `unverifiable`.
   Cite the evidence. Do not assume which side of a mismatch is wrong: the file may be wrong, or the
   run may have been launched wrongly.
4. **Report and log** as [report.md](report.md) shows: counts first, then every claim that is not
   verified, then whether the write-up can go ahead. Add a row to `hub/experiments/e004.checks.md`.
   Change nothing until the user says which side is right.

Done when every claim has a verdict with evidence, the report is posted and the log has its row.

## Older projects with a dashboard

There, `e###/setup.md` is checked as above, with job logs in place of stamps, and typed numbers are
checked too:

- First run `check_experiments.py` and `check_map.py` from `research-dashboard/scripts/`, and report
  what they print.
- Compare every number in `e###/results.md` with the output named in its "Produced by:" line.
  Recompute it when that is offline and takes minutes, and check one aggregate per table against the
  raw file.
- Compare every copy (dashboard, topic file, interpretation, pages) with `results.md`, and flag any
  that quotes a run marked `superseded by`.
- The log is `e###/checks.md`, which `check_experiments.py` reads.
