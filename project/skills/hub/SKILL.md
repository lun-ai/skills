---
name: hub
description: >
  The results hub of a research project: launches runs with a stamp (job, code version, settings,
  input fingerprints), builds every number, table and chart value from stamped results, shows which
  are out of date, and records the author's approvals. Use to run an experiment, add or change a
  number, table or chart value, rebuild results, find out what is stale, approve numbers, or when a
  blog or paper needs a value. Triggers: "add this result", "update the numbers", "is this up to
  date", "rebuild the results", a hub/ folder exists.
version: 1.0.0
---

# Results hub

← `project:experiments` (the number and the setup) · `project:protocol` (pass before a full run)
→ `darkroom:blog` and `paper:pipeline` (read by name) · entry point: `project:guide`

The hub is the only place that holds results. Scripts do all of the work below; no step rests on an
agent's judgement of what is current.

```
hub/
  experiments.toml      the register: question, topic, status, parents. No results     you edit
  experiments/e004.md   the setup of one experiment (project:experiments)              you edit
  definitions.py        which value of which result file gets which name               you edit
  decisions.md          open questions for the author, and the answers                 you edit
  runs/*.json           one stamp per run                                              hub.py writes
  approvals.json, takeaways.json    the author's decisions                             hub.py writes
  build/                numbers.json, tables/, data/, STATUS.md                        hub.py writes
  hub.py, reader.py     the tool; update by running init.py again
```

Commit all of `hub/`: it is small. Large outputs stay where the project keeps them, outside any
temporary worktree, because a deleted worktree takes its results with it.

**Install or update:** `python "$SKILL_DIR/init.py" <project folder>` (`SKILL_DIR` is this folder).
It never overwrites a file the project owns.

## Run: every run gets a stamp

Put the hub in front of the command, inside the job script when there is one:

```bash
python hub/hub.py run --exp E004 --name heldout \
    --out results/e004/summary.json --input data/e004/items.jsonl --set temperature=0 \
    -- python scripts/e004/analyse.py --config configs/e004.yaml
```

- The script writes the stamp: time, Slurm job, commit, command, settings, and a fingerprint of every
  code file, settings file, input and output. Nobody types a stamp or edits one.
- Paths are read as you type them, from the folder you run the command in. Stamps store them relative
  to the project.
- Files named in the command are found by themselves, and so are the project's Python files they
  import. Name the rest: `--input` for data the code opens on its own, `--code` for code started
  another way, `--settings` for a settings file. **A file that is not in the stamp cannot make a
  number out of date**, so check the list in `hub/runs/` after an experiment's first run.
- Stamp each stage (generate, score, analyse) as its own run. A later stage names the earlier one's
  output as `--input`, and "out of date" passes down the chain.
- The same `--name` replaces the stamp, which is right for a rerun. Another arm or an array task gets
  its own name, such as `heldout-$SLURM_ARRAY_TASK_ID`.
- `--smoke` marks a small test run; its numbers never pass as final. `--reused` is for a resumed run
  that found its outputs already complete.
- A run that fails, writes no output or whose code changed while it ran is recorded as failed and
  gets no stamp. In a project with a protocol, the protocol's verdict is copied into the stamp.

## Define: give a value a name

In `hub/definitions.py`, one function per set of result files:

```python
@experiment("E004")
def steering(h):
    s = h.json("results/e004/summary.json")
    two = h.number("SteerOutcomeTwo", s["shift"]["+2"], "+.1f", "points",
                   what="Change in outcome score against a random direction, strength 2")
    three = h.number("SteerOutcomeThree", s["shift"]["+3"], "+.1f", "points", what="The same at strength 3")
    h.number("SteerWins", s["wins"], of=41, what="Scenarios where the steered reply scored higher")
    h.series("SteerOutcome", [two, three])                                    # values of a chart
    h.table("SteerTable", ["Setting", "Outcome"], [["strength 2", two], ["strength 3", three]])
```

- Names are CamelCase, letters and digits. They say what was measured: `SteerOutcomeTwo`, not `N1`.
- `what` is one plain sentence on what was measured. Never what it means.
- A table cell is a label or a named number. A bare number is refused, so write a label as
  "strength 2".
- `h.json`, `h.jsonl`, `h.csv` and `h.path` open files and record them. A number depends on every
  file its function opens.
- `h.data("Name", "file.csv", what=...)` publishes a small file for a figure with too many points to
  name.
- Do simple arithmetic here (a difference, a percentage). Statistics belong in a stamped analysis
  script, so they get a code version.
- Rounding is decided once, here. Every reader prints the same digits.

## Build: refresh everything

```bash
python hub/hub.py build    # writes build/, prints each number that changed, old -> new
python hub/hub.py check    # exit 1 if build/ is behind; for CI or a commit hook
```

| Status | Meaning |
|---|---|
| `current` | the result file, code, settings and inputs all match the stamp |
| `out of date` | something changed since the run; `STATUS.md` says what, and shows the command |
| `unstamped` | no stamped run wrote the file |
| `smoke run only` | it comes from a small test run |

A number from a full run that read a smoke run's output is also `smoke run only`.

**Build where the results are.** A build opens the result files, so it runs on the machine that has
them. Another machine reads the committed `hub/build/`; the blog and the paper need nothing else.

The time of a run is recorded and never used to decide this. The hub does not rerun experiments: it
says what to rerun, and the user decides on anything costly. Commit `hub/` after a build.

## Approve: the author's decision

A number starts as `not reviewed`. A draft may show it; a finished post or a final paper may not.

```bash
python hub/hub.py approve --used blog/numbers_used/part3.json --evidence "review tick 2026-12-30, build ab12cd34"
python hub/hub.py approve SteerOutcomeTwo --evidence "Lun, 2026-12-30: 'the steering numbers are fine'"
```

- **Run it only after the author approved**, in words or with a post's review tick, and quote that in
  `--evidence`. The script cannot tell who approved, so a false entry is a false record.
- `--used` approves exactly what the author read. It refuses if a value has changed since.
- The approval drops by itself when the printed value or its `what` changes. A rerun that gives the
  same value keeps it.
- A number that is not current needs `--accept "<the author's reason>"`, for example for an old,
  expensive run. A new cause of staleness ends the acceptance.
- **Takeaways are the author's.** Record one with `hub.py takeaway "... {{num: Name}} ..." --evidence
  "..."` only when they said it or approved the wording. A result in it is `{{num: Name}}`; a
  setting is `{{setting: 2}}`; a bare number is refused. Do not offer your own reading; the status
  page flags a takeaway whose numbers moved.

## How readers use it

| Reader | A number | A chart | A comparison the text makes |
|---|---|---|---|
| `darkroom:blog` | `{{result: Name}}`, `{{num: Name}}` | `series: label = {{series: Name}}` | `<!-- check: A > B -->` |
| `paper:pipeline` | `\PaperNumber{Name}` | `Ledger(...).series("Name")` in a figure script | `% check: A > B` |

`reader.py` serves all of them. Checks compare the numbers **as printed**, so two values that round to
the same digits are not "higher".

## Done when

`hub.py build` ran without an error, every number the request is about is `current` or its cause is
in your reply, the changed numbers are listed for the user, and nothing was approved without the
author. After changing the tool itself, run `tests/` (the command is at the top of the test file).
