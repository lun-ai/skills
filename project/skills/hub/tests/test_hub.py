"""The hub, the blog build and the paper build together, on a made-up project.

    uv run --no-project --python 3.12 --with pytest --with markdown==3.7 --with matplotlib pytest -q project/skills/hub/tests
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

FAMILY = Path(__file__).resolve().parents[2]
REPO = FAMILY.parents[1]
INIT = FAMILY / "hub" / "init.py"
BLOG = REPO / "darkroom/skills/blog/scripts/build.py"
PAPER = REPO / "paper/skills/pipeline/kit"
ENV = {**{k: v for k, v in os.environ.items() if not k.startswith("SLURM")}, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t", "PYTHONDONTWRITEBYTECODE": "1"}

ANALYSE = """import json, sys
from helpers import scale
d = json.load(open(sys.argv[1]))
json.dump({k: scale(v) for k, v in d.items()}, open(sys.argv[2], "w"))
"""
DEFINITIONS = """from hub import experiment

@experiment("E001")
def accuracy(h):
    s = h.json("results/summary.json")
    plain = h.number("AccPlain", s["plain"], ".1f", "%", what="Claims judged correctly, plain prompt")
    hint = h.number("AccHint", s["hint"], ".1f", "%", what="Claims judged correctly, with the hint")
    h.number("Wins", 41, of=41, what="Scenarios where the hint scored higher")
    h.number("Drop", -1234.5, ",.1f", what="A large negative number")
    h.series("Acc", [plain, hint])
    h.table("AccTable", ["Prompt", "Accuracy (%)"], [["Plain", plain], ["With_hint", hint]])
    h.data("Raw", "results/summary.json", what="The two accuracies")
"""


class Project:
    def __init__(self, root):
        self.root = root

    def __call__(self, *cmd, ok=True, env=None):
        r = subprocess.run([str(c) for c in cmd], cwd=self.root, env={**ENV, **(env or {})}, capture_output=True, text=True)
        out = r.stdout + r.stderr
        assert (r.returncode == 0) is ok, out
        return out

    def hub(self, *a, **k):
        return self(sys.executable, "hub/hub.py", *a, **k)

    def paper(self, *a, **k):
        return self(sys.executable, "paper/paper.py", *a, **k)

    def blog(self, **k):
        return self(sys.executable, BLOG, "blog/blog.toml", **k)

    def analyse(self, *extra, name="full", ok=True, **k):
        return self.hub("run", "--exp", "E001", "--name", name, "--out", "results/summary.json", *extra, "--",
                        sys.executable, "scripts/analyse.py", "data/in.json", "results/summary.json", ok=ok, **k)

    def write(self, name, text):
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def edit(self, name, a, b):
        t = (self.root / name).read_text(encoding="utf-8")
        assert a in t
        self.write(name, t.replace(a, b))

    def ledger(self):
        return json.loads((self.root / "hub/build/numbers.json").read_text(encoding="utf-8"))

    def status(self, n="AccPlain"):
        self.hub("build")
        return self.ledger()["numbers"][n]["status"]


@pytest.fixture
def p(tmp_path):
    q = Project(tmp_path)
    q.write("scripts/analyse.py", ANALYSE)
    q.write("scripts/helpers.py", "def scale(v):\n    return 100 * v\n")
    q.write("data/in.json", '{"plain": 0.75, "hint": 0.872}')
    (tmp_path / "results").mkdir()
    q("git", "init", "-q")
    q("git", "add", ".")
    q("git", "commit", "-qm", "x")
    q(sys.executable, INIT, tmp_path)
    assert q.hub("new", "Does a hint help?", "--topic", "hints").strip() == "E001"
    q.write("hub/definitions.py", DEFINITIONS)
    return q


# ---------------------------------------------------------------- stamps and freshness

def test_stamp_records_job_code_settings_inputs(p):
    p.write("cfg.yaml", "t: 0")
    p.analyse("--settings", "cfg.yaml", "--set", "temperature=0", env={"SLURM_JOB_ID": "77"})
    s = json.loads((p.root / "hub/runs/E001-full.json").read_text())
    assert s["job"] == "77" and len(s["commit"]) == 40 and s["settings"] == {"temperature": "0"}
    assert set(s["code"]) == {"scripts/analyse.py", "scripts/helpers.py"}  # the import was found
    assert set(s["inputs"]) == {"data/in.json"} and set(s["settings_files"]) == {"cfg.yaml"}
    assert p.status() == "current"


@pytest.mark.parametrize("file", ["scripts/analyse.py", "scripts/helpers.py", "data/in.json", "results/summary.json"])
def test_any_change_makes_numbers_out_of_date(p, file):
    p.analyse()
    assert p.status() == "current"
    p.write(file, (p.root / file).read_text() + "\n")
    assert p.status() == "out of date"
    assert file in (p.root / "hub/build/STATUS.md").read_text()
    p.analyse()
    assert p.status() == "current"


def test_unstamped_and_smoke(p):
    p.write("results/summary.json", '{"plain": 1.0, "hint": 2.0}')
    assert p.status() == "unstamped"
    p.analyse("--smoke")
    assert p.status() == "smoke run only"


def test_out_of_date_passes_down_the_chain(p):
    p.analyse()
    p.write("scripts/second.py", "import json\nd = json.load(open('results/summary.json'))\njson.dump(d, open('results/two.json', 'w'))\n")
    p.hub("run", "--exp", "E001", "--name", "second", "--out", "results/two.json", "--input", "results/summary.json", "--",
          sys.executable, "scripts/second.py")
    p.edit("hub/definitions.py", "results/summary.json", "results/two.json")
    assert p.status() == "current"
    p.write("data/in.json", '{"plain": 0.1, "hint": 0.2}')
    assert p.status() == "out of date"


def test_a_failed_run_keeps_the_last_good_stamp(p):
    p.analyse()
    good = (p.root / "hub/runs/E001-full.json").read_text()
    p.write("scripts/analyse.py", "raise SystemExit(3)")
    p.analyse(ok=False)
    assert (p.root / "hub/runs/E001-full.json").read_text() == good
    assert p.status() == "out of date"
    assert "exit code 3" in (p.root / "hub/build/STATUS.md").read_text()


def test_a_run_must_write_its_output(p):
    p.analyse()
    os.utime(p.root / "results/summary.json", (1, 1))
    p.write("scripts/analyse.py", "pass")
    assert "not written by this run" in p.analyse(ok=False)
    p.analyse("--reused")
    p.hub("run", "--exp", "E009", "--name", "x", "--out", "y", "--", "true", ok=False)


# ---------------------------------------------------------------- definitions

@pytest.mark.parametrize("line, why", [
    ('h.number("Bad", float("nan"), ".1f", what="x")', "finite"),
    ('h.number("bad", 1, what="x")', "bad name"),
    ('h.number("AccPlain", 1, what="x")', "twice"),
    ('h.number("Bad", 1.5, what="x")', "format"),
    ('h.table("T", ["a", "b"], [["x", "87.2"]])', "typed number"),
    ('h.table("T", ["a", "b"], [["x", 87.2]])', "typed number"),
    ('h.series("T", [1, 2])', "h.number"),
    ('h.json("results/none.json")', "missing"),
])
def test_bad_definitions_stop_the_build(p, line, why):
    p.analyse()
    p.write("hub/definitions.py", DEFINITIONS + f"    {line}\n")
    assert why in p.hub("build", ok=False)


def test_the_register_takes_no_results(p):
    p.edit("hub/experiments.toml", 'topic = "hints"', 'topic = "hints"\nresult = "it works"')
    assert "results belong in definitions.py" in p.hub("build", ok=False)


def test_check_notices_an_edited_build(p):
    p.analyse()
    p.hub("build")
    p.hub("check")
    before = p.ledger()
    p.hub("build")
    assert p.ledger() == before
    p.edit("hub/build/numbers.json", "75.0%", "95.0%")
    assert "behind" in p.hub("check", ok=False)


def test_next_number_looks_at_other_branches(p):
    p("git", "add", ".")
    p("git", "commit", "-qm", "hub")
    p("git", "checkout", "-qb", "other")
    assert p.hub("new", "Second?").strip() == "E002"
    p("git", "commit", "-qam", "e2")
    p("git", "checkout", "-q", "-")
    assert p.hub("new", "Third?").strip() == "E003"


# ---------------------------------------------------------------- approval

def test_approval_drops_when_the_value_changes(p):
    p.analyse()
    p.hub("build")
    p.hub("approve", "AccPlain", "--evidence", "Lun: ok")
    assert p.ledger()["numbers"]["AccPlain"]["ready"] and not p.ledger()["numbers"]["AccHint"]["ready"]
    p.write("scripts/helpers.py", "def scale(v):\n    return 100 * v + 0\n")
    p.analyse()
    p.hub("build")
    assert p.ledger()["numbers"]["AccPlain"]["ready"]  # rerun, same value
    p.write("data/in.json", '{"plain": 0.5, "hint": 0.872}')
    p.analyse()
    assert "AccPlain: 75.0% -> 50.0%" in p.hub("build")
    d = p.ledger()["numbers"]["AccPlain"]
    assert not d["ready"] and "was 75.0%" in d["review"]


def test_stale_numbers_need_the_authors_reason(p):
    p.analyse()
    p.write("scripts/helpers.py", "def scale(v):\n    return 100*v\n")
    p.hub("approve", "AccPlain", "--evidence", "Lun: ok", ok=False)
    p.hub("approve", "AccPlain", "--evidence", "Lun: ok", "--accept", "only spacing changed")
    assert p.ledger()["numbers"]["AccPlain"]["ready"]
    p.write("data/in.json", "{}")  # a new cause ends the acceptance
    p.hub("build")
    assert not p.ledger()["numbers"]["AccPlain"]["ready"]


def test_takeaways(p):
    p.analyse()
    assert "typed number" in p.hub("takeaway", "The hint reaches 87.2%", "--evidence", "x", ok=False)
    p.hub("takeaway", "In E001 the hint reaches {{num: AccHint}}", "--evidence", "Lun said so")
    assert "the hint reaches 87.2%" in (p.root / "hub/build/STATUS.md").read_text()
    p.write("data/in.json", '{"plain": 0.75, "hint": 0.5}')
    p.analyse()
    p.hub("build")
    assert "AccHint was 87.2%" in (p.root / "hub/build/STATUS.md").read_text()


# ---------------------------------------------------------------- blog

POST = """---
part: 1
status: unfinished
date: 2026-12-30
experiments: E001
---

# Does a hint help?

## 0. Motivation

Why: an early try reached {{num: AccHint}}.

## 1. The test (30 Dec 2026)

**Question.** Does a hint help?

**Dataset.** Claims.

**Evaluation.** The share judged correctly.

```chart
type: bars
ylabel: Share judged correctly, in percent
groups: plain, hint
series: accuracy = {{series: Acc}}
caption: The hint raises the share judged correctly.
```

## What the results say, in plain words

**Does it help?** Yes: {{result: AccHint}} against {{result: AccPlain}}, in {{result: Wins}} scenarios. <!-- check: AccHint > AccPlain -->
"""


@pytest.fixture
def b(p):
    p.analyse()
    p.hub("build")
    p.write("blog/blog.toml", '[series]\nname = "S"\nhub = "../hub/build/numbers.json"\n[[posts]]\nsource = "part1.md"\nout = "part1"\n')
    p.write("blog/part1.md", POST)
    return p


def test_blog_draft_and_finished(b):
    out = b.blog()
    page = (b.root / "blog/site/part1/index.html").read_text()
    assert "part1.md: ok" in out and "3 number(s) not ready" in out
    assert ">87.2</text>" in page and ">75.0</text>" in page  # the bars print the hub's digits
    assert "87.2%" in page and "41 of 41" in page and "{{" not in page and "check:" not in page
    used = json.loads((b.root / "blog/numbers_used/part1.json").read_text())
    assert used == {"AccHint": "87.2%", "AccPlain": "75.0%", "Wins": "41 of 41"}
    b.edit("blog/part1.md", "status: unfinished", "status: finished")
    assert "not ready" in b.blog(ok=False)
    b.hub("approve", "--used", "blog/numbers_used/part1.json", "--evidence", "tick")
    assert "part1.md: ok" in b.blog()


def test_approval_refuses_a_value_the_author_did_not_read(b):
    b.blog()
    b.write("data/in.json", '{"plain": 0.75, "hint": 0.9}')
    b.analyse()
    assert "rebuild and ask again" in b.hub("approve", "--used", "blog/numbers_used/part1.json", "--evidence", "tick", ok=False)


@pytest.mark.parametrize("a, z, why", [
    ("{{result: AccHint}}", "{{result: 87.2% | results/summary.json}}", "typed by hand"),
    ("{{result: AccHint}}", "87.2%", "without a macro"),
    ("{{series: Acc}}", "75, 87.2", "typed values"),
    ("{{result: AccHint}}", "{{result: Nope}}", "not in the hub"),
    ("AccHint > AccPlain -->", "AccHint < AccPlain -->", "is false"),
])
def test_blog_problems(b, a, z, why):
    b.edit("blog/part1.md", a, z)
    assert why in b.blog(ok=False)


def test_blog_without_a_hub_is_unchanged(b):
    b.edit("blog/blog.toml", 'hub = "../hub/build/numbers.json"\n', "")
    b.write("blog/part1.md", POST.replace("{{series: Acc}}", "75, 87.2").replace("{{num: AccHint}}", "87.2%")
            .replace("{{result: AccHint}}", "{{result: 87.2% | s}}").replace("{{result: AccPlain}}", "{{result: 75.0% | s}}")
            .replace("{{result: Wins}}", "{{result: 41 of 41 | s}}"))
    assert "part1.md: ok" in b.blog()
    assert not (b.root / "blog/numbers_used").exists()


# ---------------------------------------------------------------- paper

TEX = r"""\documentclass{article}
\usepackage{booktabs,graphicx}
\input{generated/numbers.tex}
\begin{document}
The hint reaches \PaperNumber{AccHint}, above \PaperNumber{AccPlain}. % check: AccHint > AccPlain
The drop is \PaperNumber{Drop}. See Table~\ref{t}.
\begin{table}\input{generated/tables/AccTable.tex}\caption{Accuracy.}\label{t}\end{table}
\includegraphics{figures/out/fig_example.pdf}
\end{document}
"""


@pytest.fixture
def t(p):
    p.analyse()
    p.hub("build")
    (p.root / "paper/figures").mkdir(parents=True)
    for f, to in (("paper.py", "paper.py"), ("paper.toml", "paper.toml"), ("figures/example.py", "figures/fig_example.py")):
        p.write(f"paper/{to}", (PAPER / f).read_text(encoding="utf-8").replace('led.series("Accuracy")', 'led.series("Acc")'))
    p.write("paper/main.tex", TEX)
    p.paper("build")
    return p


def test_paper_from_draft_to_final(t):
    out = t.paper("check")
    assert "main.tex:5 AccHint new -> 87.2%" in out and "not ready" in out
    t.paper("check", "--final", ok=False)
    t.paper("reviewed")
    t.hub("approve", "--used", "paper/checked.json", "--evidence", "Lun: ok")
    t.paper("build")
    assert "ok (final)" in t.paper("check", "--final")
    text = (t.root / "paper/generated/numbers.tex").read_text()
    assert r"{87.2\%}" in text and "{$-$1{,}234.5}" in text
    assert r"With\_hint & \PaperNumber{AccHint}" in (t.root / "paper/generated/tables/AccTable.tex").read_text()
    shared = (t.root / "paper/generated/numbers.json").read_text()
    assert "results/" not in shared and "scripts/" not in shared  # nothing private goes to the paper
    t.paper("readable")
    assert r"reaches 87.2\%, above 75.0\%" in (t.root / "paper/main_readable.tex").read_text()


def test_paper_lists_the_lines_whose_numbers_moved(t):
    t.paper("reviewed")
    t.write("data/in.json", '{"plain": 0.75, "hint": 0.7}')
    t.analyse()
    t.hub("build")
    assert "behind the hub" in t.paper("check", ok=False)
    t.paper("build")
    out = t.paper("check", ok=False)
    assert "AccHint > AccPlain` is false" in out and "main.tex:5 AccHint 87.2% -> 70.0%" in out and "main.tex:6" not in out


@pytest.mark.parametrize("a, z, why", [
    (r"\PaperNumber{Drop}", r"\PaperNumber{Nope}", "not in the hub"),
    (r"\ref{t}", r"\ref{u}", "has no label"),
    ("fig_example.pdf", "gone.pdf", "missing figure"),
    (r"\input{generated/tables/AccTable.tex}", "\\begin{tabular}{lr}\nPlain & 75.0 \\\\\n\\end{tabular}", "typed number in a table"),
])
def test_paper_errors(t, a, z, why):
    t.edit("paper/main.tex", a, z)
    assert why in t.paper("check", ok=False)


def test_paper_notes_a_typed_result(t):
    t.edit("paper/main.tex", "See Table", r"It is 87.2\% there. See Table")
    assert "possible typed result" in t.paper("check")


def test_paper_works_without_the_hub_but_is_not_final(t):
    (t.root / "hub").rename(t.root / "elsewhere")
    assert "synced last time" in t.paper("build")
    t.paper("check")
    assert "freshness was not checked" in t.paper("check", "--final", ok=False)


def test_where(b):
    out = b.hub("where")
    assert "1 experiments, 1 run stamps, next number E002" in out and "blog/blog.toml reads the hub" in out and "paper: none" in out


@pytest.mark.skipif(not (shutil.which("pdflatex") and shutil.which("latexmk")), reason="needs LaTeX")
def test_the_pdf_compiles_and_an_unknown_name_stops_it(t):
    if subprocess.run(["kpsewhich", "booktabs.sty"], capture_output=True).returncode:
        t.write("paper/booktabs.sty", "\\let\\toprule\\hline\\let\\midrule\\hline\\let\\bottomrule\\hline\n")
    t.paper("pdf")
    assert (t.root / "paper/build/main.pdf").stat().st_size > 1000
    t.edit("paper/main.tex", "AccHint}, above", "Nope}, above")
    assert "Unknown paper number: Nope" in t.paper("pdf", ok=False)


# ---------------------------------------------------------------- found in the error check of 2026-12-30

def test_run_reads_paths_from_the_folder_it_is_started_in(p):
    r = subprocess.run([sys.executable, "../hub/hub.py", "run", "--exp", "E001", "--name", "full", "--out", "../results/summary.json",
                        "--", sys.executable, "analyse.py", "../data/in.json", "../results/summary.json"],
                       cwd=p.root / "scripts", env=ENV, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    s = json.loads((p.root / "hub/runs/E001-full.json").read_text())
    assert set(s["outputs"]) == {"results/summary.json"} and set(s["inputs"]) == {"data/in.json"}
    assert set(s["code"]) == {"scripts/analyse.py", "scripts/helpers.py"}
    assert p.status() == "current"


def test_a_smoke_run_upstream_keeps_numbers_from_being_final(p):
    p.analyse("--smoke", name="smoke")
    p.write("scripts/second.py", "import json\nd = json.load(open('results/summary.json'))\njson.dump(d, open('results/two.json', 'w'))\n")
    p.hub("run", "--exp", "E001", "--name", "second", "--out", "results/two.json", "--input", "results/summary.json", "--",
          sys.executable, "scripts/second.py")
    p.edit("hub/definitions.py", 'h.json("results/summary.json")', 'h.json("results/two.json")')
    p.edit("hub/definitions.py", 'h.data("Raw", "results/summary.json"', 'h.data("Raw", "results/two.json"')
    assert p.status() == "smoke run only"


def test_a_data_file_may_be_binary(p):
    p.analyse()
    (p.root / "results/points.bin").write_bytes(bytes(range(256)))
    p.write("hub/definitions.py", DEFINITIONS + '    h.data("Points", "results/summary.json", what="x")\n'
            '\n\n@experiment("E001")\ndef points(h):\n    h.data("Bin", "results/points.bin", what="Raw points")\n')
    p.hub("build")
    assert (p.root / "hub/build/data/Bin.bin").read_bytes() == bytes(range(256))
    p.hub("check")
    assert p.ledger()["data"]["Bin"]["status"] == "unstamped"


def test_a_takeaway_may_name_a_setting(p):
    p.analyse()
    p.hub("takeaway", "At strength {{setting: 2}} the hint reaches {{num: AccHint}}", "--evidence", "Lun said so")
    assert "At strength 2 the hint reaches 87.2%" in (p.root / "hub/build/STATUS.md").read_text()


def test_numbers_only_a_figure_shows_can_be_approved(t):
    t.write("paper/figures/fig_raw.py", 'from reader import Ledger\nopen("figures/out/raw.txt", "w").write(Ledger("generated/numbers.json").data("Raw").read_text())\n')
    t.paper("build")
    assert "Raw (data" in t.paper("check", "--final", ok=False)
    t.paper("reviewed")
    assert "Raw" in json.loads((t.root / "paper/checked.json").read_text())
    t.hub("approve", "--used", "paper/checked.json", "--evidence", "Lun: ok")
    t.paper("build")
    assert "ok (final)" in t.paper("check", "--final")


def test_a_typed_number_can_be_declared(t):
    t.edit("paper/main.tex", r"\input{generated/tables/AccTable.tex}", "\\begin{tabular}{lr}\nLayer & 45 \\\\ % typed: a setting\n\\end{tabular}")
    out = t.paper("check")
    assert "typed number in a table" not in out and "kept by a `% typed:` mark" in out


def test_no_bytecode_is_left_in_the_hub_or_the_paper(t):
    env = {k: v for k, v in ENV.items() if k != "PYTHONDONTWRITEBYTECODE"}
    t.write("blog/blog.toml", '[series]\nname = "S"\nhub = "../hub/build/numbers.json"\n[[posts]]\nsource = "part1.md"\nout = "part1"\n')
    t.write("blog/part1.md", POST)
    for cmd in (["hub/hub.py", "build"], ["paper/paper.py", "build"], ["paper/paper.py", "check"], [str(BLOG), "blog/blog.toml"]):
        subprocess.run([sys.executable, *cmd], cwd=t.root, env=env, capture_output=True)
    assert [f for d in ("hub", "paper/generated") for f in (t.root / d).rglob("__pycache__")] == []


def test_a_new_series_has_a_place_for_the_hub(p):
    import tomllib
    p(sys.executable, BLOG, "init", "blog", "--series", "S", "--parts", "2")
    cfg = tomllib.loads((p.root / "blog/blog.toml").read_text())
    assert cfg["series"]["hub"] == "" and len(cfg["posts"]) == 2
    out = p.blog(ok=False)  # the empty scaffold still asks for its experiments line, as before, and nothing else breaks
    assert "experiments:" in out and "Traceback" not in out and "hub" not in out


def test_the_kit_has_no_figure_that_runs_before_it_is_adapted():
    assert list((PAPER / "figures").glob("fig_*.py")) == []
