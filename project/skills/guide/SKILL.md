---
name: guide
description: >
  Single entry point for a research project: sets up a new one, resumes an existing one, and calls
  the skills that register experiments, run them, build the results hub, and feed the blog and the
  paper. Use first whenever the user starts or returns to a research or engineering effort with
  experiments and names no specific skill ("set up this project", "where are we", "continue",
  "organise these questions", "update the results everywhere", "sync the blog and the paper",
  "which numbers are out of date"). Also use when a project has a hub/ folder.
version: 1.0.0
---

# Project guide

Every result has one path, and each step has one owner:

```
question → experiment → run → hub → blog, slides, video
                                  → paper
```

| Step | Skill | Takes | Gives |
|---|---|---|---|
| Register and design | `project:experiments` | the user's question, through `plan:grilling` | a number (`E004`) and a setup file |
| Check before a full run | `project:protocol` | the setup | a pass or fail |
| Run, stamp, build | `project:hub` | code, settings, data | named numbers, tables, chart values, `STATUS.md` |
| Check a setup | `project:checker` | the setup file, the code, the stamps | a list of mismatches |
| Write for readers | `darkroom:blog` | names from the hub | posts; the author's approval of a post also approves its numbers |
| Present | `darkroom:slides`, `darkroom:video` | values copied from `hub/build/numbers.json`; no program checks them yet | a deck, a video |
| Write the paper | `paper:pipeline` | names from the hub | LaTeX tables, figures, PDF, and a checked text |

**The one rule: a result is never typed.** It is a name that the hub fills in. An agent that wants
to record a finding registers an experiment, stamps the run and defines a number. There is no
free-form place for results, and what a result means is the author's to say.

## 1. See what the project has

If the project has a `hub/` folder, run:

```bash
python hub/hub.py where     # what exists, what is connected, what is missing
python hub/hub.py build     # refresh; then read hub/build/STATUS.md
```

`hub.py` needs Python 3.11 (`uv run --python 3.12 python hub/hub.py ...` where the project's is older).

| What you find | Do |
|---|---|
| No `hub/`, no `DASHBOARD.md` | Set the project up (step 2) |
| No `hub/`, a `DASHBOARD.md` | An older project. Keep using `research-dashboard`, and offer once to move to a hub (below) |
| `hub/` exists | Read `STATUS.md` and `hub/decisions.md`, then go to the row in step 3 that fits the request |

## 2. Set up a project, in this order

Do the steps the request needs and stop there: a project without results has no blog yet.

1. **Hub:** install it as `project:hub` describes (one command). Add to the project's `CLAUDE.md`:
   "Results live in `hub/`. Start from the `project:guide` skill. Never type a result."
2. **Experiments:** `project:experiments` turns the user's questions into registered experiments.
   Confirm the list and its order with the user.
3. **Protocol:** offer `project:protocol` when an experiment will launch paid or long runs.
4. **Runs and numbers:** `project:hub`, for each experiment as it runs.
5. **Blog:** `darkroom:blog`, with `hub = "../hub/build/numbers.json"` in `blog.toml`.
6. **Paper:** `paper:pipeline`, when the user wants the paper set up.

Done when `hub.py where` lists every piece the user asked for as connected.

## 3. Come back to a project

| Request sounds like | Go to |
|---|---|
| A new question; design or change an experiment | `project:experiments` |
| Smoke test, launch the full run | `project:protocol` if the project has one, then `project:hub` (Run) |
| New results; "analyse this"; "add this number" | `project:hub` (Define, Build) |
| What is out of date; update everything | Below, "Bring everything up to date" |
| Is this setup what really ran | `project:checker` |
| Rebuild, write or approve a post | `darkroom:blog` |
| Update, check or finish the paper | `paper:pipeline` |

**Bring everything up to date:**

1. `hub.py build`, then read "Not up to date" in `STATUS.md`. It names the cause and the last command.
2. Rerun what is cheap, through `hub.py run`. Ask the user before anything that costs money or long
   GPU time.
3. `hub.py build` again. It prints every number that changed, old and new.
4. Build the blog (`darkroom:blog`) and the paper (`paper.py build`, then `paper.py check`).
5. Report the changed numbers, the posts and lines they touch, and what is still out of date.

## Moving an older project from a dashboard

Offer it; never do it unasked. Install the hub, copy each experiment's question, status and parents
into `experiments.toml` with **its old number**, and move setup files as they are. Define numbers from
the result files, never from the dashboard's text. Old runs have no stamp, so their numbers show as
`unstamped` until they are rerun or the user accepts them. The dashboard stays as a read-only archive.

## Neighbours

`plan:guide` for an idea that is not an experiment yet · `paper:guide` for reading, writing and
reviewing papers · `infra:guide` for Slurm and GPUs · `visual:guide` for one-off pages and charts.

## Names in other installations

Where these skills are installed one by one instead of as this group, drop the prefix:
`project:<name>` is `<name>`.
