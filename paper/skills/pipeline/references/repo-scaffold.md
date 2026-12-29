# Scaffolding a New Manuscript Pipeline

This guide walks through setting up a reproducible manuscript pipeline from scratch.
The result is a repository where every number, figure, and table traces to source data
and the full paper regenerates from a single `make paper-reproduce` command.

Create every file below exactly as shown, then adapt. The code is tested as a set: the
Makefile runs modules with the repository root on `PYTHONPATH`, and the tests in Step 6
check the rest.

Requirements: Python 3.10 or newer with `pandas`, `matplotlib` and `pytest`; GNU Make;
`latexmk` for `make paper-pdf`.

---

## Step 1: Create the Directory Structure

```bash
mkdir -p paper/figures/{shared,supp,analyses,outputs,tests} \
         paper/tables/{shared,supp,outputs,tests} \
         paper/{numbers_source,shared,publishing_artifacts,archive,docs} \
         paper/publishing/{shared,tests} \
         paper_artifacts/{inputs,derived} \
         paper_artifacts/numbers/{groups,tests}
```

Create `__init__.py` in every Python package directory, and keep the empty output
directories in git:

```bash
for d in paper paper/figures paper/figures/shared paper/figures/supp paper/figures/analyses \
         paper/tables paper/tables/shared paper/tables/supp \
         paper/shared paper/publishing paper/publishing/shared \
         paper_artifacts paper_artifacts/derived paper_artifacts/numbers \
         paper_artifacts/numbers/groups; do
  touch "$d/__init__.py"
done
touch paper/figures/outputs/.gitkeep paper/tables/outputs/.gitkeep \
      paper/publishing_artifacts/.gitkeep paper_artifacts/inputs/.gitkeep
```

Add `build/`, `__pycache__/`, `.pytest_cache/` and the LaTeX by-products (`*.aux`, `*.bbl`,
`*.blg`, `*.fdb_latexmk`, `*.fls`, `*.log`, `*.out`) to `.gitignore`.

## Step 2: Create the Shared Path Modules

Create `paper/shared/paths.py`, the single source of truth for all canonical paths:

```python
"""Canonical paths for the manuscript pipeline."""
from __future__ import annotations

import os
from pathlib import Path

REPO_ROOT: Path = Path(__file__).resolve().parents[2]
PAPER: Path = REPO_ROOT / "paper"
PAPER_ARTIFACTS: Path = REPO_ROOT / "paper_artifacts"
DERIVED: Path = PAPER_ARTIFACTS / "derived"

# The editable manuscript, relative to the repository root. The Makefile sets PAPER_MAIN.
MAIN_TEX: Path = REPO_ROOT / os.environ.get("PAPER_MAIN", "paper/main_development.tex")

# Add curated input paths here as the project grows, for example:
# EXPERIMENT_RESULTS: Path = DERIVED / "experiment_results" / "results.parquet"
```

Create `paper/figures/shared/paths.py`:

```python
"""Figure output paths."""
from __future__ import annotations

from pathlib import Path

from paper.shared.paths import PAPER, REPO_ROOT

__all__ = ["FIGURE_OUTPUTS", "REPO_ROOT", "output_dir"]

FIGURE_OUTPUTS: Path = PAPER / "figures" / "outputs"


def output_dir(figure_id: str) -> Path:
    """Return the output directory of a figure, creating it if needed."""
    path = FIGURE_OUTPUTS / figure_id
    path.mkdir(parents=True, exist_ok=True)
    return path
```

Create `paper/tables/shared/paths.py`:

```python
"""Table output paths."""
from __future__ import annotations

from pathlib import Path

from paper.shared.paths import PAPER

TABLE_OUTPUTS: Path = PAPER / "tables" / "outputs"


def output_dir(table_id: str) -> Path:
    """Return the output directory of a table, creating it if needed."""
    path = TABLE_OUTPUTS / table_id
    path.mkdir(parents=True, exist_ok=True)
    return path
```

Build both output paths from `PAPER`. Counting parent folders from the file itself is easy
to get wrong by one level, which silently sends outputs to `paper/outputs/`.

## Step 3: Create the Paper Number System

### 3a. The PaperNumber dataclass

Create `paper_artifacts/numbers/paper_number.py`:

```python
"""One number in the manuscript, with its provenance."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class PaperNumber:
    macro_name: str  # CamelCase, letters and digits only
    value: object  # raw value, for auditing
    display_value: str  # LaTeX-ready text, e.g. "1{,}234"
    unit: str  # "count", "percent", "percentage_points", ...
    source_dataset: str  # curated file that was read, relative to the repository
    source_script: str
    source_function_or_query: str
    upstream_raw_artifacts: str  # raw files behind the curated one
    manuscript_location: str
    description: str
    operation_summary: str  # filter, denominator and arithmetic in plain English
    raw_inputs: list[str] = field(default_factory=list)
    derived_inputs: list[str] = field(default_factory=list)
    number_group: str = ""
```

### 3b. The number builder

Create `paper_artifacts/numbers/build.py`:

```python
"""Write paper_numbers.tex, .tsv and .json from the registered number groups."""
from __future__ import annotations

import csv
import dataclasses
import io
import json
import re

from paper.shared.paths import PAPER
from paper_artifacts.numbers.paper_number import PaperNumber
from paper_artifacts.numbers.registry import collect_all_numbers

NUMBERS_DIR = PAPER / "numbers_source"
FIELDS = [f.name for f in dataclasses.fields(PaperNumber)]
OPTIONAL = {"raw_inputs", "derived_inputs", "number_group"}

# An unknown name stops the LaTeX run. A bare \csname would print nothing instead.
HEADER = r"""% Generated by paper_artifacts/numbers/build.py. Do not edit.
\providecommand{\PaperNumber}[1]{%
  \ifcsname PaperNumber@#1\endcsname\csname PaperNumber@#1\endcsname
  \else\errmessage{Unknown paper number: #1}\fi}
"""


def validate(numbers: list[PaperNumber]) -> None:
    seen: set[str] = set()
    for n in numbers:
        if not re.fullmatch(r"[A-Z][A-Za-z0-9]*", n.macro_name):
            raise ValueError(f"Bad macro name: {n.macro_name!r}")
        if n.macro_name in seen:
            raise ValueError(f"Duplicate macro name: {n.macro_name}")
        seen.add(n.macro_name)
        blank = [f for f in FIELDS if f not in OPTIONAL and str(getattr(n, f)).strip() == ""]
        if blank:
            raise ValueError(f"{n.macro_name} has no {', '.join(blank)}")


def render(numbers: list[PaperNumber]) -> dict[str, str]:
    """Return the text of each output file, keyed by file name."""
    validate(numbers)
    tex = HEADER + "".join(
        rf"\expandafter\def\csname PaperNumber@{n.macro_name}\endcsname{{{n.display_value}}}" + "\n"
        for n in numbers
    )
    rows = [dataclasses.asdict(n) for n in numbers]
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=FIELDS, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: "; ".join(v) if isinstance(v, list) else v for k, v in row.items()})
    return {
        "paper_numbers.tex": tex,
        "paper_numbers.tsv": buffer.getvalue(),
        "paper_numbers.json": json.dumps(rows, indent=2, default=str) + "\n",
    }


def main() -> None:
    numbers = collect_all_numbers()
    NUMBERS_DIR.mkdir(parents=True, exist_ok=True)
    for name, text in render(numbers).items():
        (NUMBERS_DIR / name).write_text(text, encoding="utf-8")
    print(f"Built {len(numbers)} paper numbers")


if __name__ == "__main__":
    main()
```

Keep these properties when adapting it:

- Each value is stored under `PaperNumber@<name>`, so a number can never overwrite an
  existing LaTeX command, and a misspelt name is an error in the LaTeX log.
- The ledger has no timestamp. A rerun without changes writes identical files, which the
  tests rely on.
- The TSV always has its header row, also with no numbers registered.

### 3c. The registry

Create `paper_artifacts/numbers/registry.py`:

```python
"""Registry of number groups. Each group module exposes collect() -> list[PaperNumber]."""
from __future__ import annotations

from paper_artifacts.numbers.paper_number import PaperNumber

# Import a module from paper_artifacts.numbers.groups and list it here to activate it:
# from paper_artifacts.numbers.groups import model_comparison
_GROUPS: list = []


def collect_all_numbers() -> list[PaperNumber]:
    return [number for group in _GROUPS for number in group.collect()]
```

## Step 4: Create the Publishing Export System

Create `paper/publishing/shared/exports.py`:

```python
"""Contract for the TSV files that hold the data behind each figure and table."""
from __future__ import annotations

import importlib
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import PurePosixPath
from types import ModuleType

import pandas as pd

from paper.shared.paths import PAPER, REPO_ROOT


@dataclass(frozen=True)
class PublishingContext:
    """Inputs shared by all export providers. Add fields when several need the same data."""


@dataclass(frozen=True)
class PublishingExport:
    artifact_id: str  # for example "figures/main/<figure_id>"
    filename: str  # ends in .tsv
    frame: pd.DataFrame
    float_format: str | None = None

    def __post_init__(self) -> None:
        path = PurePosixPath(self.artifact_id)
        if path.is_absolute() or ".." in path.parts or not path.parts:
            raise ValueError(f"Bad artifact_id: {self.artifact_id!r}")
        if "/" in self.filename or not self.filename.endswith(".tsv"):
            raise ValueError(f"Bad filename: {self.filename!r}")

    @property
    def relative_path(self) -> PurePosixPath:
        return PurePosixPath(self.artifact_id) / self.filename


def discover_export_modules() -> list[ModuleType]:
    """Import every figure and table make.py."""
    modules = []
    for root in (PAPER / "figures", PAPER / "tables"):
        for make_file in sorted(root.rglob("make.py")):
            parts = make_file.relative_to(REPO_ROOT).with_suffix("").parts
            if not {"outputs", "tests", "__pycache__"} & set(parts):
                modules.append(importlib.import_module(".".join(parts)))
    return modules


def collect_exports(
    modules: Iterable[ModuleType], context: PublishingContext
) -> list[PublishingExport]:
    exports: list[PublishingExport] = []
    seen: set[PurePosixPath] = set()
    for module in modules:
        provider = getattr(module, "publishing_exports", None)
        for export in provider(context) if provider else ():
            if export.relative_path in seen:
                raise ValueError(f"Duplicate export: {export.relative_path}")
            seen.add(export.relative_path)
            exports.append(export)
    return exports
```

Create `paper/publishing/make.py`, the runner behind `make paper-publishing-artifacts`:

```python
"""Write the TSV exports of all figures and tables to publishing_artifacts/."""
from __future__ import annotations

from paper.publishing.shared.exports import (
    PublishingContext,
    collect_exports,
    discover_export_modules,
)
from paper.shared.paths import PAPER

OUT = PAPER / "publishing_artifacts"


def main() -> None:
    exports = collect_exports(discover_export_modules(), PublishingContext())
    for export in exports:
        path = OUT / export.relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        export.frame.to_csv(path, sep="\t", index=False, float_format=export.float_format)
    print(f"Wrote {len(exports)} publishing exports")


if __name__ == "__main__":
    main()
```

Create `paper/publishing/readable.py`, the generator behind `make paper-readable`:

```python
"""Write a readable copy of the manuscript: every \\PaperNumber replaced by its value."""
from __future__ import annotations

import re

from paper.shared.paths import MAIN_TEX
from paper_artifacts.numbers.registry import collect_all_numbers

SUFFIX = "_development"


def readable_text(source: str, values: dict[str, str]) -> str:
    def replace(match: re.Match) -> str:
        name = match.group(1)
        if name is None:  # a LaTeX comment: leave it as it is
            return match.group(0)
        if name not in values:
            raise KeyError(f"Unknown paper number: {name}")
        return values[name]

    return re.sub(r"(?<!\\)%.*|\\PaperNumber\{(\w+)\}", replace, source)


def main() -> None:
    if not MAIN_TEX.stem.endswith(SUFFIX):
        print(f"No readable copy: {MAIN_TEX.name} is not named *{SUFFIX}.tex")
        return
    target = MAIN_TEX.with_name(MAIN_TEX.stem.removesuffix(SUFFIX) + ".tex")
    values = {n.macro_name: n.display_value for n in collect_all_numbers()}
    header = f"% Generated from {MAIN_TEX.name} by paper/publishing/readable.py. Do not edit.\n"
    target.write_text(header + readable_text(MAIN_TEX.read_text("utf-8"), values), encoding="utf-8")
    print(f"Wrote {target.name}")


if __name__ == "__main__":
    main()
```

## Step 5: Create the Makefile

Create `Makefile` at the repository root. Recipe lines start with a tab.

```makefile
# Manuscript pipeline. See paper/README.md.
# MAIN is the editable manuscript, relative to the repository root, without the .tex suffix.
MAIN ?= paper/main_development
# In a uv project: make PY="uv run python" ..., or change the default here.
PY   ?= python
export PYTHONPATH := $(CURDIR)

DATASETS := $(wildcard paper_artifacts/derived/*/extract.py)
FIGURES  := $(wildcard paper/figures/fig_*/make.py paper/figures/supp/*/make.py paper/figures/analyses/*/make.py)
TABLES   := $(wildcard paper/tables/table_*/make.py paper/tables/supp/*/make.py)

ifdef DATASET
DATASETS := $(wildcard paper_artifacts/derived/$(DATASET)/extract.py)
ifeq ($(DATASETS),)
$(error No dataset named "$(DATASET)")
endif
endif
ifdef FIGURE
FIGURES := $(wildcard paper/figures/fig_$(FIGURE)/make.py paper/figures/supp/supp_fig_$(FIGURE)/make.py paper/figures/analyses/$(FIGURE)/make.py)
ifeq ($(FIGURES),)
$(error No figure module named "$(FIGURE)")
endif
endif
ifdef TABLE
TABLES := $(wildcard paper/tables/table_$(TABLE)/make.py paper/tables/supp/supp_table_$(TABLE)/make.py)
ifeq ($(TABLES),)
$(error No table module named "$(TABLE)")
endif
endif

# Runs each script on its own recipe line, so the first failure stops make.
define run
$(PY) $(1)

endef

.NOTPARALLEL:
.PHONY: help paper-artifacts paper-figures paper-tables paper-numbers \
        paper-publishing-artifacts paper-readable paper-pdf paper-check paper-reproduce

help:
	@echo "paper-artifacts [DATASET=x]  curate raw data"
	@echo "paper-figures [FIGURE=x]     render figures"
	@echo "paper-tables [TABLE=x]       render table snippets"
	@echo "paper-numbers                write number macros and their ledger"
	@echo "paper-publishing-artifacts   write the data behind figures and tables as TSV"
	@echo "paper-readable               write the readable copy of $(MAIN).tex"
	@echo "paper-pdf                    compile $(MAIN).tex into build/"
	@echo "paper-check                  run the consistency checks"
	@echo "paper-reproduce              all of the above, in order"

paper-artifacts:
	@echo "$(words $(DATASETS)) dataset(s)"
	$(foreach f,$(DATASETS),$(call run,$(f)))

paper-figures:
	@echo "$(words $(FIGURES)) figure(s)"
	$(foreach f,$(FIGURES),$(call run,$(f)))

paper-tables:
	@echo "$(words $(TABLES)) table(s)"
	$(foreach f,$(TABLES),$(call run,$(f)))

paper-numbers:
	$(PY) -m paper_artifacts.numbers.build

paper-publishing-artifacts:
	$(PY) -m paper.publishing.make

paper-readable:
	PAPER_MAIN=$(MAIN).tex $(PY) -m paper.publishing.readable

paper-pdf: paper-readable
	cd $(dir $(MAIN)) && latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build $(notdir $(MAIN)).tex

paper-check:
	PAPER_MAIN=$(MAIN).tex $(PY) -m pytest -q paper paper_artifacts

paper-reproduce: paper-artifacts paper-figures paper-tables paper-numbers \
                 paper-publishing-artifacts paper-pdf paper-check
	@echo "Full paper pipeline complete."
```

How it behaves:

- A new `make.py` or `extract.py` in the folders above is found by the wildcards. No
  Makefile edit is needed to add or remove a figure, table or dataset.
- `FIGURE=x`, `TABLE=x` and `DATASET=x` stop with an error when nothing has that name.
- Shared code runs as a module (`python -m ...`) and artifact scripts run with the
  repository root on `PYTHONPATH`. Running `python paper_artifacts/numbers/build.py`
  directly fails, because Python then cannot import `paper_artifacts`.
- A manuscript that lives at the repository root (for example one that Overleaf compiles)
  is selected with `MAIN ?= <name>`. Its paths then start with `paper/`, and
  `make paper-readable` reports that it has no readable copy.

## Step 6: Create the Tests

`make paper-check` runs these. Test file names must be unique across the repository.

Create `paper_artifacts/numbers/tests/test_numbers.py`:

```python
import dataclasses
import re
import shutil
import subprocess

import pytest

from paper.shared.paths import MAIN_TEX, PAPER
from paper_artifacts.numbers.build import NUMBERS_DIR, render, validate
from paper_artifacts.numbers.paper_number import PaperNumber
from paper_artifacts.numbers.registry import collect_all_numbers

# Synthetic value that exists only in this test.
DUMMY = PaperNumber(
    "TestDummy", 1, "1", "count", "none", "test", "none", "none", "none", "test", "none"
)


def _tex(path):
    """File text without LaTeX comments."""
    return re.sub(r"(?<!\\)%.*", "", path.read_text("utf-8"))


def _sources():
    return [MAIN_TEX, *(PAPER / "tables" / "outputs").rglob("*.tex")]


def test_generated_files_match_the_registry():
    for name, text in render(collect_all_numbers()).items():
        assert (NUMBERS_DIR / name).read_text("utf-8") == text, f"{name}: run make paper-numbers"


def test_every_used_number_exists():
    known = {n.macro_name for n in collect_all_numbers()}
    used = {m for p in _sources() for m in re.findall(r"\\PaperNumber\{(\w+)\}", _tex(p))}
    assert used - known == set()


def test_pipeline_files_used_by_the_manuscript_exist():
    """Generated files are named relative to the folder of the manuscript."""
    pattern = r"\\(?:input|includegraphics)(?:\[[^]]*\])?\{([^}]*(?:outputs|numbers_source)/[^}]+)\}"
    used = re.findall(pattern, _tex(MAIN_TEX))
    assert [f for f in used if not (MAIN_TEX.parent / f).exists()] == []


def test_validation_rejects_duplicates_and_missing_provenance():
    with pytest.raises(ValueError):
        validate([DUMMY, DUMMY])
    with pytest.raises(ValueError):
        validate([dataclasses.replace(DUMMY, operation_summary="")])


@pytest.mark.skipif(shutil.which("pdflatex") is None, reason="needs pdflatex")
@pytest.mark.parametrize("name, ok", [("TestDummy", True), ("TestUnknown", False)])
def test_macros_compile_and_unknown_names_fail(tmp_path, name, ok):
    (tmp_path / "n.tex").write_text(render([DUMMY])["paper_numbers.tex"])
    (tmp_path / "t.tex").write_text(
        r"\documentclass{article}\input{n.tex}\begin{document}\PaperNumber{%s}\end{document}" % name
    )
    command = ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "t.tex"]
    assert (subprocess.run(command, cwd=tmp_path, capture_output=True).returncode == 0) is ok
```

Create `paper/figures/tests/test_figure_boundaries.py`:

```python
from paper.shared.paths import PAPER

DATA_SUFFIXES = {".csv", ".json", ".parquet", ".tex", ".tsv"}
FIGURES = PAPER / "figures"


def test_figures_hold_no_data_files():
    assert [p for p in FIGURES.rglob("*") if p.suffix in DATA_SUFFIXES] == []


def test_figure_code_writes_no_data_and_reads_no_exports():
    banned = ("to_csv(", "to_parquet(", "to_json(", "publishing_artifacts")
    sources = [p for p in FIGURES.rglob("*.py") if "tests" not in p.parts]
    bad = [(p.name, word) for p in sources for word in banned if word in p.read_text("utf-8")]
    assert bad == []
```

Create `paper/tables/tests/test_table_boundaries.py`:

```python
import re

from paper.shared.paths import PAPER

TABLES = PAPER / "tables"


def test_table_outputs_hold_only_tex():
    files = [p for p in (TABLES / "outputs").rglob("*") if p.is_file() and p.name != ".gitkeep"]
    assert [p for p in files if p.suffix != ".tex"] == []


def test_table_code_does_not_use_figure_helpers_or_exports():
    banned = ("paper.figures.shared", "publishing_artifacts")
    sources = [p for p in TABLES.rglob("*.py") if "tests" not in p.parts]
    bad = [(p.name, word) for p in sources for word in banned if word in p.read_text("utf-8")]
    assert bad == []


def test_numeric_cells_use_paper_numbers():
    """A cell that is only a number must come from a \\PaperNumber macro."""
    bad = []
    for path in (TABLES / "outputs").rglob("*.tex"):
        for line in path.read_text("utf-8").splitlines():
            for cell in line.removesuffix(r"\\").split("&"):
                if "&" in line and re.fullmatch(r"\s*\$?[+-]?\d[\d.,{}]*(\\%)?\$?\s*", cell):
                    bad.append((path.name, cell.strip()))
    assert bad == []
```

Create `paper/publishing/tests/test_publishing_artifacts.py`:

```python
import pandas as pd
import pytest

from paper.publishing.shared.exports import (
    PublishingContext,
    PublishingExport,
    collect_exports,
    discover_export_modules,
)


def test_exports_are_valid_and_non_empty():
    for export in collect_exports(discover_export_modules(), PublishingContext()):
        assert not export.frame.empty, export.relative_path


@pytest.mark.parametrize("artifact_id, filename", [("../x", "a.tsv"), ("/x", "a.tsv"), ("x", "a.csv")])
def test_bad_export_paths_are_rejected(artifact_id, filename):
    with pytest.raises(ValueError):
        PublishingExport(artifact_id, filename, pd.DataFrame())
```

## Step 7: Create the LaTeX Manuscript Skeleton

Create `paper/main_development.tex` with the number macro import:

```latex
\documentclass{article}  % or your target class
\usepackage{graphicx}

% Import generated paper-number macros
\input{numbers_source/paper_numbers.tex}

\begin{document}

\title{Your Paper Title}
\author{Authors}
\maketitle

\section{Introduction}
% Use \PaperNumber{MacroName} for any result-derived claim.
% Example: We evaluated \PaperNumber{ExperimentSampleCount} samples.

\section{Results}
% Include generated figures:
% \includegraphics[width=\linewidth]{figures/outputs/<figure_id>/<file>.pdf}

% Include generated table snippets:
% \input{tables/outputs/<path>/<file>.tex}

% Add \bibliographystyle{...} and \bibliography{references} with the first citation.
\end{document}
```

## Step 8: Add a README

Document the directory layout, data flow, and make targets in `paper/README.md`.
Follow the pattern in the Architecture section of SKILL.md. Record any place where the
repository departs from this layout, such as a manuscript at the root.

## Step 9: First Verification

```bash
make paper-numbers        # Writes the three ledger files; the .tex holds only \PaperNumber
make paper-check          # All tests pass
make paper-pdf            # Compiles the skeleton into paper/build/
```

If the manuscript is edited on Overleaf, commit the generated outputs
(`figures/outputs/`, `tables/outputs/`, `numbers_source/`), because Overleaf cannot run
Python.

---

## Checklist

- [ ] Directory structure created with `__init__.py` files
- [ ] `paper/shared/paths.py` with REPO_ROOT, PAPER_ARTIFACTS and MAIN_TEX
- [ ] `paper/figures/shared/paths.py` and `paper/tables/shared/paths.py` with `output_dir()`
- [ ] `paper_artifacts/numbers/` with PaperNumber, build.py, registry.py
- [ ] `paper/publishing/` with `shared/exports.py`, `make.py` and `readable.py`
- [ ] Makefile with all paper-* targets
- [ ] The four test files
- [ ] `main_development.tex` skeleton with `\input{numbers_source/paper_numbers.tex}`
- [ ] README documenting the data flow
- [ ] `make paper-numbers`, `make paper-check` and `make paper-pdf` succeed
