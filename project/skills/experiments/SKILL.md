---
name: experiments
description: >
  Register and design the experiments of a research project: one number per experiment (E001,
  E002, ...), an agreed setup file, and the loop from question to reported result. Use when the user
  has open questions to partition or plan, wants a new experiment, arm or offline re-analysis,
  asks how much effort something takes, asks "which experiment was that", or before any empirical
  test is run, including re-scoring stored outputs. Projects with a DASHBOARD.md and no hub/ use
  research-dashboard instead.
version: 1.0.0
---

# Experiments

← `project:guide` (entry point), `plan:grilling` (the interview) → `project:protocol` (check before a
full run), `project:hub` (run, define, build)

An experiment is a question, a number and a setup. Its results are never written here: they are
named numbers in the hub.

## Register

```bash
python hub/hub.py new "Does steering change what the model writes?" --topic steering --from E001
```

It takes the next free number, looking at every branch, adds the entry to `hub/experiments.toml` and
creates `hub/experiments/e004.md` from the setup template. Commit it at once, so parallel work sees
the number.

- **A new number** for any test whose design is not yet agreed: a new question, dataset, metric or
  scoring, a comparison that separates two causes, or a re-analysis whose number may be acted on.
  Free and offline tests count.
- **No new number** for arms, seeds, reruns and fixes of an agreed design. A changed design gets a new
  number, with `--from` its parent.
- Never reuse or renumber. An abandoned experiment keeps its number.
- The register holds question, topic, status, parents and date. The build refuses anything else.
- **A batch of questions:** group them into topics that share a method or dataset, estimate the effort
  per experiment (time, money, what it depends on), propose the order, and confirm all three with the
  user before building anything.

## The loop, per experiment

1. **Grill the design** with `plan:grilling`: hypothesis, arms and what each holds fixed, data,
   metric, budget, stopping point. Write the agreed design into the setup file. Status `designing`.
2. **Post the setting block** in chat before the first command of any test
   ([references/setting-block.md](references/setting-block.md)). Then go on, unless the test costs
   money or long shared time, or the block showed a design problem.
3. **Smoke test** on one item with one seed (`hub.py run --smoke`). In a project with a protocol, this
   is `project:protocol`, and the full run needs its PASS.
4. **Run** through `hub.py run` (`project:hub`). Status `running`.
5. **Analyse with a script**, also run through the hub. Check one aggregate by hand against the raw
   file. If two causes could explain a difference, add an arm that separates them.
6. **Define and build** the numbers in the hub. If the design changed on the way, change the setup
   file and add a row to its "Changes during execution".
7. **Report** in chat: setting first, then the numbers, then the limits and what was not done
   ([references/reporting.md](references/reporting.md)). Do not interpret unless asked.
8. Status `done` once the setup file matches what ran (`project:checker`) and the build is committed.

A finding from a scratch analysis goes the same way. If it is worth telling the user, it is worth a
stamped run and a name; otherwise say that it is unfiled and where the script is.

## The setup file

`hub/experiments/e004.md`, from [templates/setup.md](templates/setup.md). A methods section must be
writable from it alone.

- It describes the experiment **as run**. A change is made in place and logged, with the old value,
  the new value, the reason and the runs it applies to.
- **Every value has a source:** a file and line, a run stamp (`run: E004-heldout`), a decision with its
  date, or a paper. Write `?` where you do not know; never guess.
- Exact model names, decoding values, item counts and seeds. Not "default settings".
- Arms are defined once, here, by descriptive names ([references/naming.md](references/naming.md)).
- "What this cannot show" is written before the results exist.
- No results and no reading of them.

## Rules for the work

- **The user decides** a new design, a trade of cost against completeness, a scope change that a smoke
  test showed, and which side of a mismatch is right. Everything after that is yours to do. Put a
  question that waits for them in `hub/decisions.md`.
- **Small evaluation sets** need a discrimination floor and a budget of looks before they decide
  anything ([references/small-eval-sets.md](references/small-eval-sets.md)).
- **Jobs:** name them after the experiment (`E004-heldout`), prefer runs that can resume, and check a
  job's real state before calling it failed. Slurm itself is `infra:slurm`.
- Descriptive names everywhere; `E004` is the only bare code, paired with its subject at first mention.

Done when the experiment is in the register with the right status, its setup file has a source for
every value, and any result is a named number in a fresh build.
