---
name: pipeline
description: >
  Build and check a LaTeX paper from the project's results hub: number macros, generated tables,
  figures, the PDF, and a check of the text against the numbers. Use to set up a paper repository,
  add a number, table or figure to the paper, "update the paper with the new results", "regenerate
  the figures", audit the numbers or wording of a manuscript, look for typos and broken references,
  or prepare a final version. Also covers a manuscript with its own update script and no hub. Does not
  draft prose: that is paper:writing or nature:writing.
version: 2.0.0
---

# Paper pipeline

← `project:hub` (every number, table and chart value) → `paper:reviewer`, `darkroom:slides`
· entry points: `paper:guide`, `project:guide`

Two steps, always in this order: **build** the paper from the hub, then **check** the text against it.
This skill computes no result. A wrong, missing or stale number is fixed in `project:hub`, and then
the paper is built again.

**No hub in the project?** If the paper has its own build, follow
[references/no-hub.md](references/no-hub.md). Otherwise set the hub up first (`project:guide`).

```
paper/
  paper.toml          where the manuscript and the hub are                    you edit
  main.tex            the manuscript                                          the author edits
  figures/fig_*.py    one script per figure; writes figures/out/              you edit
  generated/          numbers.tex, tables/, numbers.json, data/, reader.py    paper.py writes
  checked.json        the numbers the wording was last read against           paper.py writes
```

## Set up

1. Copy `kit/paper.py`, `kit/paper.toml` and `kit/figures/` from this folder into the paper folder. The
   paper may be its own repository, for example one that Overleaf reads.
2. Set `main` and `hub` in `paper.toml`. `figures/example.py` is a pattern only: the build runs files named
   `fig_*.py`, so copy it to `fig_<name>.py` when the paper gets its first figure.
3. In the preamble: `\usepackage{booktabs,graphicx}` and `\input{generated/numbers.tex}`. If the
   manuscript is in another folder than `paper.py`, write the paths from the manuscript's folder.
4. Run `paper.py build`, then `paper.py check`.
5. Commit `generated/` and `figures/out/`, because Overleaf cannot run scripts. Git-ignore LaTeX's own
   by-products.

`generated/` holds names, values, what was measured and the review state. File paths, commands and
job numbers stay in the hub. Check for anything private before sharing it.

## Build

```bash
python paper/paper.py build     # Python 3.11; the figures need matplotlib
```

| To add | Do |
|---|---|
| A number | Define it in the hub, build both, write `\PaperNumber{Name}` in the text |
| A table | `h.table` in the hub, then `\input{generated/tables/Name.tex}`. For a special layout, write the `tabular` by hand with `\PaperNumber{Name}` in each number cell |
| A figure | `figures/fig_<name>.py`, reading `Ledger("generated/numbers.json")`: `.series("Name")`, `.shown("Name")`, or `.data("Name")` for a file with many points. Save to `figures/out/`. Write the names as plain strings, so the check can see them |
| A comparison in the text | `% check: NameA > NameB` at the end of the line. Also `A - B >= 5`, `Low > 0`, `A > B > C` |
| A typed number that is meant (a label, a setting, a cited value) | `% typed: <why>` at the end of the line. The check then lists it as a note |

A figure script draws and computes nothing that the text reports. For journal figures, `nature:figure`
gives the style; the values still come from the hub. Remove a number, table or figure by deleting its
use first, then its definition or script.

## Check

```bash
python paper/paper.py check             # while writing
python paper/paper.py check --final     # before sharing or submitting
```

**By the program:**

| Finding | Draft | Final |
|---|---|---|
| A name that is not in the hub; a typed number in a table; a comparison that is false | error | error |
| Generated files behind the hub; a missing file, figure, label or citation | error | error |
| A number that is out of date, unstamped or not approved | note | error |
| A line whose number moved since the wording was last read | listed | error |
| The hub is not on this machine, so freshness is unknown | note | error |
| A possible typed result in the prose; small LaTeX slips | note | note |

**By reading.** Take the lines under "READ AGAIN" and follow
[references/wording.md](references/wording.md). A program cannot tell whether "substantial" still
fits. You report what may no longer fit, the author decides, and only then:

```bash
python paper/paper.py reviewed          # the wording was read against these numbers
```

Look at every "possible typed result": turn it into a hub number, or tell the author why it stays.

## Finish

1. `check --final` lists what is missing. Out-of-date numbers go back to `project:hub`.
2. If the author approves the paper's numbers, record it:
   `hub.py approve --used paper/checked.json --evidence "<their words, date>"`. `checked.json` holds
   the numbers in the text, the tables and the figures. Then build again.
3. Run `project:checker` on each experiment the methods section describes.
4. `paper.py pdf` compiles with latexmk. `paper.py readable` writes a copy of the main file with every
   number filled in, for a venue or a co-author who needs plain text.

Done when `check --final` ends in `ok (final)`, the PDF compiles, and your reply lists every number
that changed, every line the wording reading flagged, and what was not checked. For a draft: the same
with `check`, and the notes named.
