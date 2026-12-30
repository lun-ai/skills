"""The results hub: every run is stamped, and every number, table and chart value is built from stamped runs.

    python hub/hub.py new "Does steering change the text?" --topic steering --from E001
    python hub/hub.py run --exp E002 --name heldout --out results/e002/summary.json -- python scripts/analyse.py
    python hub/hub.py build           rebuild hub/build/ and STATUS.md
    python hub/hub.py check           exit 1 if hub/build/ is not what a build would write now
    python hub/hub.py approve Name... --evidence "Lun, 2026-12-30: 'part 3 is approved'"
    python hub/hub.py takeaway "Text with {{num: Name}}" --evidence "..."
    python hub/hub.py where           what this project has, and what is missing

Files a person or an agent edits: experiments.toml, definitions.py, decisions.md, experiments/e###.md.
Files only this script writes: runs/, approvals.json, takeaways.json, build/.
Standard library only. `run` works on Python 3.9; the rest needs 3.11.
"""
from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import importlib.util
import io
import json
import math
import os
import re
import shlex
import subprocess
import sys
import time
from datetime import date, datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True  # keep hub/ free of __pycache__
HUB = Path(__file__).resolve().parent
ROOT = HUB.parent
sys.path.insert(0, str(HUB))
from reader import NAME, HubError, Ledger  # noqa: E402

RUNS, BUILD = HUB / "runs", HUB / "build"
CODE = {".py", ".sh", ".r", ".jl", ".ipynb"}
SETTINGS = {".yaml", ".yml", ".toml", ".cfg", ".ini"}
STATUSES = ["planned", "designing", "running", "done", "abandoned"]
KEYS = {"question", "topic", "status", "from", "created"}


# ------------------------------------------------------------------ files and fingerprints

def rel(path) -> str:
    p = Path(path)
    p = p if p.is_absolute() else ROOT / p
    try:
        return p.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return p.resolve().as_posix()  # data kept outside the project


def at(name: str) -> Path:
    return Path(name) if Path(name).is_absolute() else ROOT / name


def read_json(path: Path, default=None):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def write(path: Path, content) -> None:
    """Write text or bytes through a temporary file, so a stopped job never leaves half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    tmp.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
    os.replace(tmp, path)


def same(path: Path, content) -> bool:
    return path.exists() and path.read_bytes() == (content if isinstance(content, bytes) else content.encode("utf-8"))


class Fingerprints:
    """sha256 of files and folders. Unchanged files (same size and time) are not read again."""

    def __init__(self, cached: bool = True):
        self.file = HUB / ".cache.json"
        try:
            self.known = read_json(self.file, {}) if cached else {}
        except ValueError:
            self.known = {}
        self.new = False

    def of(self, name: str) -> str | None:
        p = at(name)
        if p.is_dir():
            h = hashlib.sha256()
            for f in sorted(p.rglob("*")):
                if f.is_file() and "__pycache__" not in f.parts:
                    h.update(f"{f.relative_to(p).as_posix()} {self._file(f)}\n".encode())
            return h.hexdigest()
        return self._file(p) if p.is_file() else None

    def _file(self, p: Path) -> str:
        s, key = p.stat(), str(p)
        if self.known.get(key, [])[:2] == [s.st_size, s.st_mtime_ns]:
            return self.known[key][2]
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for block in iter(lambda: f.read(1 << 20), b""):
                h.update(block)
        self.known[key], self.new = [s.st_size, s.st_mtime_ns, h.hexdigest()], True
        return h.hexdigest()

    def save(self) -> None:
        if self.new:
            write(self.file, json.dumps(self.known))


def git(*args) -> str:
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


# ------------------------------------------------------------------ run: launch a command and stamp it

def local_imports(script: Path, seen: set) -> set:
    """The project's own Python files that a script imports, directly or through others."""
    if script in seen or script.suffix != ".py":
        return seen
    seen.add(script)
    try:
        tree = ast.parse(script.read_text(encoding="utf-8"))
    except (SyntaxError, UnicodeDecodeError):
        return seen
    for node in ast.walk(tree):
        names, bases = [], [script.parent, ROOT, ROOT / "src"]
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                bases = [script.parents[node.level - 1]]
            stem = node.module or ""
            names = [stem, *(f"{stem}.{a.name}".strip(".") for a in node.names)]
        for name in filter(None, names):
            for base in bases:
                parts = name.split(".")
                packages = [base.joinpath(*parts[:i], "__init__.py") for i in range(1, len(parts) + 1)]
                for f in [base.joinpath(*parts).with_suffix(".py"), *packages]:
                    if f.is_file() and ROOT in f.resolve().parents:
                        local_imports(f.resolve(), seen)
    return seen


def cmd_run(a) -> int:
    command = a.command[1:] if a.command[:1] == ["--"] else a.command
    if not command:
        raise HubError("no command given: put it after --")
    if not re.fullmatch(r"[\w.-]+", a.name):
        raise HubError("a run name holds letters, digits, dots, dashes and underscores only")
    if not re.search(rf"^\[{a.exp}\]", (HUB / "experiments.toml").read_text(encoding="utf-8"), re.M):
        raise HubError(f"{a.exp} is not registered in hub/experiments.toml")
    here = lambda x: rel(Path(x).resolve())  # paths are read as typed, from the folder the command runs in
    outs = [here(o) for o in a.out]
    code, settings, inputs = {here(c) for c in a.code}, {here(s) for s in a.settings}, {here(i) for i in a.input}
    for word in command:
        word = word.split("=", 1)[1] if word.startswith("--") and "=" in word else word
        p = Path(word)
        if not p.is_file() or here(p) in outs or Path(sys.executable).name == p.name:
            continue
        inside = ROOT in p.resolve().parents
        if p.suffix.lower() in CODE and inside:
            code.add(here(p))
        elif p.suffix.lower() in SETTINGS:
            settings.add(here(p))
        elif inside:
            inputs.add(here(p))
    for c in list(code):
        for script in ([at(c)] if at(c).is_file() else at(c).rglob("*.py")):
            code |= {rel(f) for f in local_imports(script.resolve(), set())}
    if not code:
        raise HubError("no code file found in the command: name it with --code")
    fp = Fingerprints(cached=False)

    def prints(names):
        found = {n: fp.of(n) for n in sorted(names)}
        gone = [n for n, h in found.items() if h is None]
        if gone:
            raise HubError(f"not found: {', '.join(gone)}")
        return found

    before = {"code": prints(code), "settings_files": prints(settings), "inputs": prints(inputs)}
    commit, dirty = git("rev-parse", "HEAD"), []
    for c in sorted(code | settings):
        if git("status", "--porcelain", "--", c):
            dirty.append(c)
    job = os.environ.get("SLURM_JOB_ID", "")
    if os.environ.get("SLURM_ARRAY_TASK_ID"):
        job = f"{os.environ.get('SLURM_ARRAY_JOB_ID', job)}_{os.environ['SLURM_ARRAY_TASK_ID']}"
    start = time.time()
    done = subprocess.run(command)
    now = lambda t: datetime.fromtimestamp(t, timezone.utc).isoformat(timespec="seconds")
    stamp = {"experiment": a.exp, "run": a.name, "kind": "smoke" if a.smoke else "full", "job": job,
             "started": now(start), "finished": now(time.time()), "commit": commit, "uncommitted": dirty,
             "command": " ".join(shlex.quote(c) for c in command),
             "settings": dict(s.split("=", 1) for s in a.set), **before}
    target = RUNS / f"{a.exp}-{a.name}.json"
    failed = target.with_name(f"{a.exp}-{a.name}.failed.json")

    def fail(why: str) -> int:
        write(failed, json.dumps({**stamp, "failed": why}, indent=1) + "\n")
        print(f"hub: NOT stamped, {why} (recorded in {rel(failed)})", file=sys.stderr)
        return done.returncode or 1

    if done.returncode:
        return fail(f"the command ended with exit code {done.returncode}")
    missing = [o for o in outs if not at(o).exists()]
    if missing:
        return fail(f"the run did not write {', '.join(missing)}")
    after = Fingerprints(cached=False)
    moved = [n for kind in ("code", "settings_files", "inputs") for n, h in before[kind].items() if after.of(n) != h]
    if moved:
        return fail(f"changed while the run was going: {', '.join(moved)}")
    old = []
    for o in outs:
        files = [f for f in at(o).rglob("*") if f.is_file()] if at(o).is_dir() else [at(o)]
        if not any(f.stat().st_mtime >= start - 2 for f in files):
            old.append(o)
    if old and not a.reused:
        return fail(f"not written by this run: {', '.join(old)} (a resumed run that found everything done: add --reused)")
    stamp["reused_outputs"] = old
    stamp["outputs"] = {o: after.of(o) for o in outs}
    stamp["protocol"] = next((s for o in outs for d in [at(o), at(o).parent]
                              if (s := read_json(d / "protocol_stamp.json"))), None)
    write(target, json.dumps(stamp, indent=1) + "\n")
    failed.unlink(missing_ok=True)
    print(f"hub: stamped {rel(target)}" + (f"; uncommitted code: {', '.join(dirty)}" if dirty else ""), file=sys.stderr)
    return 0


# ------------------------------------------------------------------ is a result file up to date

class Freshness:
    def __init__(self):
        self.fp, self.memo = Fingerprints(), {}
        self.stamps = [read_json(f) for f in sorted(RUNS.glob("*.json")) if not f.name.endswith(".failed.json")]
        self.stamps.sort(key=lambda s: s["finished"])

    def stamp_of(self, name: str) -> dict | None:
        """The latest run that wrote this file, or the folder that holds it."""
        for s in reversed(self.stamps):
            if any(name == o or name.startswith(o.rstrip("/") + "/") for o in s["outputs"]):
                return s
        return None

    def state(self, name: str) -> tuple[str, list[str], dict | None]:
        """(status, reasons, stamp) of one result file."""
        if name in self.memo:
            return self.memo[name]
        self.memo[name] = ("current", [], None)  # a file that feeds itself ends here
        s = self.stamp_of(name)
        if s is None:
            result = ("unstamped", [f"no stamped run wrote {name}"], None)
        else:
            why = []
            for o, h in s["outputs"].items():
                if (name == o or name.startswith(o.rstrip("/") + "/")) and self.fp.of(o) != h:
                    why.append(f"{o} is not what the run wrote")
            for kind, word in [("code", "code"), ("settings_files", "settings"), ("inputs", "input")]:
                for n, h in s[kind].items():
                    now = self.fp.of(n)
                    if now != h:
                        why.append(f"{word} {n} {'is gone' if now is None else 'changed'} since the run")
            smoke = s["kind"] == "smoke"
            for n in s["inputs"]:
                up = self.stamp_of(n)
                if up is not None and up is not s:  # the input is another run's output
                    above = self.state(n)[0]
                    if above == "out of date":
                        why.append(f"input {n} is out of date itself")
                    smoke = smoke or above == "smoke run only"
            result = ("out of date" if why else "smoke run only" if smoke else "current", why, s)
        self.memo[name] = result
        return result


# ------------------------------------------------------------------ build: definitions to ledger

GROUPS = []


def experiment(number: str):
    """Marks a function in definitions.py. Everything it defines belongs to this experiment, and
    depends on every file it opens."""
    def mark(f):
        GROUPS.append((number, f))
        return f
    return mark


class Num(str):
    """A number's name. Only these go into tables and series, so no value can be typed there."""


class Builder:
    def __init__(self, fresh: Freshness):
        self.fresh, self.numbers, self.tables, self.series_, self.data_ = fresh, {}, {}, {}, {}
        self.exp, self.sources, self.names = "", [], []

    # files
    def path(self, name: str) -> Path:
        n = rel(name)
        if not at(n).exists():
            raise HubError(f"{n} is missing: build on the machine that has the results")
        if n not in self.sources:
            self.sources.append(n)
        return at(n)

    def json(self, name: str):
        return json.loads(self.path(name).read_text(encoding="utf-8"))

    def jsonl(self, name: str) -> list:
        return [json.loads(x) for x in self.path(name).read_text(encoding="utf-8").splitlines() if x.strip()]

    def csv(self, name: str) -> list[dict]:
        p = self.path(name)
        with open(p, newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f, delimiter="\t" if p.suffix == ".tsv" else ","))

    # results
    def _name(self, name: str) -> str:
        if not re.fullmatch(NAME, name):
            raise HubError(f"bad name {name!r}: letters and digits only, starting with a capital")
        if any(name in d for d in (self.numbers, self.tables, self.series_, self.data_)):
            raise HubError(f"{name} is defined twice")
        return name

    def number(self, name: str, value, fmt: str = "", unit: str = "", of: int | None = None, *, what: str) -> Num:
        """`what` says what was measured, in one plain sentence. `unit` "%" is printed with the number."""
        name = self._name(name)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            value = value.item() if hasattr(value, "item") else value
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise HubError(f"{name}: {value!r} is not a finite number")
        if not what.strip():
            raise HubError(f"{name}: say what was measured")
        if not fmt:
            if isinstance(value, float) and not value.is_integer():
                raise HubError(f"{name}: give a format such as '.1f'")
            fmt, value = ",d", int(value)
        text = format(value, fmt)
        try:
            shown = float(text.replace(",", ""))
        except ValueError:
            raise HubError(f"{name}: format {fmt!r} does not print a plain number") from None
        self.numbers[name] = {"display": text + (f" of {of:,}" if of is not None else "") + ("%" if unit == "%" else ""),
                              "shown": shown, "value": value, "unit": unit, "what": what.strip(), "experiment": self.exp}
        self.names.append(name)
        return Num(name)

    def table(self, name: str, columns: list[str], rows: list[list], caption: str = "") -> None:
        name = self._name(name)
        for r in rows:
            if len(r) != len(columns):
                raise HubError(f"table {name}: a row has {len(r)} cells for {len(columns)} columns")
            for c in r:
                if not isinstance(c, str) or (not isinstance(c, Num) and re.fullmatch(r"\s*[-+]?[\d.,]+\s*%?\s*", c)):
                    raise HubError(f"table {name}: the cell {c!r} is a typed number; define it with h.number")
        self.tables[name] = {"columns": columns, "caption": caption, "experiment": self.exp,
                             "rows": [[{"number": str(c)} if isinstance(c, Num) else {"text": c} for c in r] for r in rows]}

    def series(self, name: str, numbers: list) -> None:
        name = self._name(name)
        if not numbers or not all(isinstance(n, Num) for n in numbers):
            raise HubError(f"series {name}: every value must come from h.number")
        self.series_[name] = {"numbers": [str(n) for n in numbers], "experiment": self.exp}


    def data(self, name: str, file: str, *, what: str) -> None:
        """Publishes a small result file as it is, for a figure with too many points to name each one."""
        name, p = self._name(name), self.path(file)
        if p.stat().st_size > 5_000_000:
            raise HubError(f"{name}: {file} is over 5 MB; have the run write a smaller file for the figure")
        self.data_[name] = {"display": f"data {hashlib.sha256(p.read_bytes()).hexdigest()[:12]}", "file": f"data/{name}{p.suffix}",
                            "what": what.strip(), "experiment": self.exp, "from": rel(file)}
        self.names.append(name)

def fingerprint(d: dict) -> str:
    return hashlib.sha256(json.dumps([d["display"], d["what"], d["experiment"]]).encode()).hexdigest()[:16]


def register() -> dict:
    import tomllib
    reg = tomllib.loads((HUB / "experiments.toml").read_text(encoding="utf-8"))
    for e, d in reg.items():
        extra = set(d) - KEYS
        if not re.fullmatch(r"E\d{3,}", e):
            raise HubError(f"experiments.toml: {e} is not an experiment number")
        if extra:
            raise HubError(f"experiments.toml: {e} has {', '.join(sorted(extra))}. Only {', '.join(sorted(KEYS))} go there; "
                           "results belong in definitions.py")
        if d.get("status") not in STATUSES or not d.get("question"):
            raise HubError(f"experiments.toml: {e} needs a question and a status ({', '.join(STATUSES)})")
        lost = [p for p in d.get("from", []) if p not in reg]
        if lost:
            raise HubError(f"experiments.toml: {e} comes from {', '.join(lost)}, which is not registered")
    return reg


def compute() -> tuple[dict, dict]:
    """What build/ should hold now: {file name: text}, and the ledger."""
    reg, fresh = register(), Freshness()
    h = Builder(fresh)
    sys.modules.setdefault("hub", sys.modules[__name__])  # so `from hub import experiment` finds this file
    GROUPS.clear()
    spec = importlib.util.spec_from_file_location("definitions", HUB / "definitions.py")
    spec.loader.exec_module(importlib.util.module_from_spec(spec))
    approvals = read_json(HUB / "approvals.json", {})
    for number, f in GROUPS:
        if number not in reg:
            raise HubError(f"definitions.py uses {number}, which is not in experiments.toml")
        h.exp, h.sources, h.names = number, [], []
        f(h)
        if h.names and not h.sources:
            raise HubError(f"{f.__name__} defines numbers and opens no result file: read them with h.json, h.csv or h.path")
        states = [fresh.state(s) for s in h.sources]
        status = next((s for s in ("unstamped", "out of date", "smoke run only") if any(x[0] == s for x in states)), "current")
        why = sorted({w for x in states for w in x[1]})
        runs = sorted({f"{x[2]['experiment']}-{x[2]['run']}" for x in states if x[2]})
        for n in h.names:
            d = h.numbers.get(n) or h.data_[n]
            ok = approvals.get(n)
            review = "not reviewed" if not ok else "approved" if ok["fingerprint"] == fingerprint(d) else \
                f"changed since approval (was {ok['display']})"
            accepted = bool(ok and ok.get("accepted") == [status, why])
            d.update(status=status, why=why, review=review, sources=h.sources, runs=runs, accepted=ok["reason"] if accepted else "",
                     ready=review == "approved" and (status == "current" or accepted))
    fresh.fp.save()
    ledger = {"numbers": dict(sorted(h.numbers.items())), "tables": dict(sorted(h.tables.items())),
              "series": dict(sorted(h.series_.items())), "data": dict(sorted(h.data_.items()))}
    files = {"numbers.json": json.dumps(ledger, indent=1, ensure_ascii=False) + "\n"}
    for name, t in ledger["tables"].items():
        cell = lambda c: ledger["numbers"][c["number"]]["display"] if "number" in c else c["text"]
        files[f"tables/{name}.tsv"] = _tsv([t["columns"], *([cell(c) for c in r] for r in t["rows"])])
    for d in ledger["data"].values():
        files[d["file"]] = at(d["from"]).read_bytes()
    files["STATUS.md"] = status_page(reg, ledger, fresh)
    return files, ledger


def _tsv(rows) -> str:
    buf = io.StringIO()
    csv.writer(buf, delimiter="\t", lineterminator="\n").writerows(rows)
    return buf.getvalue()


def status_page(reg: dict, ledger: dict, fresh: Freshness) -> str:
    nums = {**ledger["numbers"], **ledger["data"]}
    line = lambda s: str(s).replace("|", "\\|").replace("\n", " ")
    out = ["# Status", "", "Written by `hub.py build`. Do not edit: change the register, the definitions or the runs.", "",
           "## Experiments", "",
           "| E# | Topic | Question | Status | From | Setup | Numbers | Ready | Runs |", "|---|---|---|---|---|---|---|---|---|"]
    for e, d in reg.items():
        mine = [n for n in nums.values() if n["experiment"] == e]
        setup = HUB / "experiments" / f"{e.lower()}.md"
        runs = [s["run"] + (" (smoke)" if s["kind"] == "smoke" else "") for s in fresh.stamps if s["experiment"] == e]
        out.append(f"| {e} | {line(d.get('topic', ''))} | {line(d['question'])} | {d['status']} | {', '.join(d.get('from', [])) or '-'} | "
                   f"{f'[setup](../experiments/{setup.name})' if setup.exists() else 'none'} | {len(mine)} | "
                   f"{sum(n['ready'] for n in mine)} | {', '.join(runs) or '-'} |")
    causes: dict = {}
    for n, d in nums.items():
        if d["status"] != "current" and not d["accepted"]:
            causes.setdefault((d["status"], tuple(d["why"])), []).append(n)
    out += ["", "## Not up to date", ""]
    for (status, why), names in causes.items():
        out += [f"- **{status}**: {', '.join(names)}", *(f"  - {w}" for w in why)]
        for r in sorted({r for n in names for r in nums[n]["runs"]}):
            s = next((s for s in fresh.stamps if f"{s['experiment']}-{s['run']}" == r), None)
            if s:
                out.append(f"  - last run {r}: `{line(s['command'])}`")
    out += [] if causes else ["Nothing."]
    waiting = [f"{n} = {d['display']} ({d['review']})" for n, d in nums.items() if d["review"] != "approved"]
    out += ["", "## Waiting for the author's review", "", *([f"- {w}" for w in waiting] or ["Nothing."])]
    failed = sorted(f.name[:-len(".failed.json")] for f in RUNS.glob("*.failed.json"))
    out += ["", "## Failed runs", "", *([f"- {f}: {read_json(RUNS / f'{f}.failed.json')['failed']}" for f in failed] or ["None."])]
    out += ["", "## Takeaways", "", "The author's own, or approved by the author. Agents add none.", ""]
    led = Ledger(ledger)
    kept = read_json(HUB / "takeaways.json", [])
    for t in kept:
        text = re.sub(r"\{\{\s*num\s*:\s*(\w+)\s*\}\}", lambda m: led.display(m[1]) if m[1] in nums else f"[{m[1]} is gone]", t["text"])
        text = re.sub(r"\{\{\s*setting\s*:\s*(.*?)\s*\}\}", r"\1", text)
        moved = [f"{n} was {v}" for n, v in t["numbers"].items() if n not in nums or nums[n]["display"] != v]
        out.append(f"- {text} ({t['on']})" + (f" **Check with the author: {'; '.join(moved)}.**" if moved else ""))
    out += [] if kept else ["None."]
    return "\n".join(out) + "\n"


def left_over(files: dict) -> list[str]:
    return [f"{d}/{f.name}" for d in ("tables", "data") for f in sorted((BUILD / d).glob("*")) if f"{d}/{f.name}" not in files]


def cmd_build(a) -> int:
    old = read_json(BUILD / "numbers.json") or {}
    old = {**old.get("numbers", {}), **old.get("data", {})}
    files, ledger = compute()
    for name, text in files.items():
        write(BUILD / name, text)
    for f in left_over(files):
        (BUILD / f).unlink()
    nums = {**ledger["numbers"], **ledger["data"]}
    for n in sorted(set(old) | set(nums)):
        if n not in nums:
            print(f"  removed {n} (was {old[n]['display']})")
        elif n in old and old[n]["display"] != nums[n]["display"]:
            print(f"  changed {n}: {old[n]['display']} -> {nums[n]['display']}")
    count = lambda s: sum(d["status"] == s for d in nums.values())
    print(f"built {len(ledger['numbers'])} numbers, {len(ledger['data'])} data files, {len(ledger['tables'])} tables, {len(ledger['series'])} series: "
          + ", ".join(f"{count(s)} {s}" for s in ("current", "out of date", "unstamped", "smoke run only") if count(s) or s == "current")
          + f"; {sum(d['ready'] for d in nums.values())} ready for a final version")
    return 0


def cmd_check(a) -> int:
    files, ledger = compute()
    stale = [n for n, content in files.items() if not same(BUILD / n, content)]
    extra = left_over(files)
    if stale or extra:
        print(f"hub/build is behind ({', '.join(stale + extra)}): run hub.py build")
        return 1
    every = {**ledger["numbers"], **ledger["data"]}
    late = [n for n, d in every.items() if not d["ready"]]
    print(f"hub/build is up to date; {len(late)} of {len(every)} numbers not ready for a final version")
    return 0


# ------------------------------------------------------------------ the author's decisions

def cmd_approve(a) -> int:
    """Records the author's approval. `--used` takes the list a blog or paper build wrote, so what is
    approved is exactly what the author read."""
    _, ledger = compute()
    nums, names = {**ledger["numbers"], **ledger["data"]}, list(a.names)
    if a.used:
        for n, shown in read_json(Path(a.used), {}).items():
            if n not in nums or nums[n]["display"] != shown:
                raise HubError(f"{n} was {shown} when it was read and is {nums[n]['display'] if n in nums else 'gone'} now: rebuild and ask again")
            names.append(n)
    if not names:
        raise HubError("name the numbers, or give --used")
    unknown = [n for n in names if n not in nums]
    if unknown:
        raise HubError(f"not in the hub: {', '.join(unknown)}")
    if not a.evidence.strip():
        raise HubError("--evidence must say how the author approved")
    late = [n for n in names if nums[n]["status"] != "current"]
    if late and not a.accept.strip():
        raise HubError("not up to date: " + "; ".join(f"{n} is {nums[n]['status']}" for n in late)
                       + ". Rerun, or pass --accept with the author's reason")
    book = read_json(HUB / "approvals.json", {})
    for n in names:
        d = nums[n]
        book[n] = {"display": d["display"], "fingerprint": fingerprint(d), "on": date.today().isoformat(), "evidence": a.evidence}
        if n in late:
            book[n].update(accepted=[d["status"], d["why"]], reason=a.accept)
    write(HUB / "approvals.json", json.dumps(dict(sorted(book.items())), indent=1, ensure_ascii=False) + "\n")
    print(f"approved {len(set(names))} number(s)")
    return cmd_build(a)


def cmd_takeaway(a) -> int:
    _, ledger = compute()
    names = re.findall(r"\{\{\s*num\s*:\s*(\w+)\s*\}\}", a.text)
    bare = re.sub(r"\{\{.*?\}\}|\bE\d{3,}\b|\b[A-Za-z][\w.-]*\d[\w.-]*", "", a.text)
    if re.search(r"\d", bare):
        raise HubError("a typed number in the takeaway: write a result as {{num: Name}} and a setting as {{setting: 2}}")
    if not a.evidence.strip():
        raise HubError("--evidence must say when and how the author said it")
    led = Ledger(ledger)
    kept = read_json(HUB / "takeaways.json", [])
    kept.append({"text": a.text, "on": date.today().isoformat(), "evidence": a.evidence, "numbers": {n: led.display(n) for n in names}})
    write(HUB / "takeaways.json", json.dumps(kept, indent=1, ensure_ascii=False) + "\n")
    return cmd_build(a)


# ------------------------------------------------------------------ register and overview

def next_number(reg: dict) -> str:
    """One past the highest number here or on any local or remote branch, so parallel work does not collide."""
    used = {int(e[1:]) for e in reg}
    name = rel(HUB / "experiments.toml")
    prefix = git("rev-parse", "--show-prefix")
    for ref in git("for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes").split():
        used |= {int(x) for x in re.findall(r"^\[E(\d+)\]", git("show", f"{ref}:{prefix}{name}"), re.M)}
    return f"E{max(used, default=0) + 1:03d}"


def cmd_new(a) -> int:
    reg = register()
    lost = [p for p in a.parents if p not in reg]
    if lost:
        raise HubError(f"not registered: {', '.join(lost)}")
    e = next_number(reg)
    f = HUB / "experiments.toml"
    q = lambda s: json.dumps(s, ensure_ascii=False)
    write(f, f.read_text(encoding="utf-8").rstrip("\n") + f"\n\n[{e}]\nquestion = {q(a.question)}\ntopic = {q(a.topic)}\n"
          f'status = "planned"\nfrom = {q(a.parents)}\ncreated = "{date.today().isoformat()}"\n')
    template = HUB / "setup_template.md"
    if template.exists():
        write(HUB / "experiments" / f"{e.lower()}.md", template.read_text(encoding="utf-8").replace("E###", e).replace("<question>", a.question))
    print(e)
    return 0


def cmd_where(a) -> int:
    skip = {".git", "node_modules", ".venv", "worktrees", "__pycache__", "site-packages"}
    found = {"blog.toml": [], "DASHBOARD.md": [], "paper.py": []}
    for d, subs, files in os.walk(ROOT):
        subs[:] = [s for s in subs if s not in skip]
        for f in found:
            if f in files:
                found[f].append(Path(d) / f)
    reg = register()
    print(f"hub: {len(reg)} experiments, {len(list(RUNS.glob('*.json')))} run stamps, next number {next_number(reg)}")
    print("build: " + ("written" if (BUILD / "numbers.json").exists() else "MISSING: define a result, then run hub.py build"))
    for b in found["blog.toml"]:
        on = re.search(r'^\s*hub\s*=\s*"[^"]+"', b.read_text(encoding="utf-8"), re.M)
        print(f"blog: {rel(b)} " + ("reads the hub" if on else "does NOT read the hub: add hub = \"...\" under [series]"))
    for p in found["paper.py"]:
        print(f"paper: {rel(p.parent)} " + ("has synced from the hub" if (p.parent / "generated/numbers.json").exists() else "has NOT synced: run paper.py build"))
    for kind, f in (("blog", "blog.toml"), ("paper", "paper.py")):
        if not found[f]:
            print(f"{kind}: none")
    for d in found["DASHBOARD.md"]:
        print(f"old dashboard: {rel(d)} (an archive; take no number from it)")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="hub.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run", help="run a command and stamp what it wrote")
    p.add_argument("--exp", required=True)
    p.add_argument("--name", required=True, help="the run's name; the same name again replaces its stamp")
    p.add_argument("--out", action="append", required=True, help="a file or folder the run writes (repeat)")
    p.add_argument("--code", action="append", default=[], help="code the command does not show, such as src/ (repeat)")
    p.add_argument("--input", action="append", default=[], help="data the run reads (repeat)")
    p.add_argument("--settings", action="append", default=[], help="a settings file the command does not show (repeat)")
    p.add_argument("--set", action="append", default=[], metavar="KEY=VALUE", help="a setting to record (repeat)")
    p.add_argument("--smoke", action="store_true", help="a small test run; its numbers never count as final")
    p.add_argument("--reused", action="store_true", help="a resumed run that found its outputs already complete")
    p.add_argument("command", nargs=argparse.REMAINDER)
    p.set_defaults(f=cmd_run)
    sub.add_parser("build").set_defaults(f=cmd_build)
    sub.add_parser("check").set_defaults(f=cmd_check)
    sub.add_parser("where").set_defaults(f=cmd_where)
    p = sub.add_parser("approve")
    p.add_argument("names", nargs="*")
    p.add_argument("--used", help="JSON list written by a blog or paper build")
    p.add_argument("--evidence", required=True, help="the author's words and date, or the review tick")
    p.add_argument("--accept", default="", help="the author's reason for accepting a number that is not current")
    p.set_defaults(f=cmd_approve)
    p = sub.add_parser("takeaway")
    p.add_argument("text")
    p.add_argument("--evidence", required=True)
    p.set_defaults(f=cmd_takeaway)
    p = sub.add_parser("new")
    p.add_argument("question")
    p.add_argument("--topic", default="")
    p.add_argument("--from", dest="parents", nargs="*", default=[])
    p.set_defaults(f=cmd_new)
    a = ap.parse_args(argv)
    if a.cmd == "run" and any("=" not in s for s in a.set):
        ap.error("--set takes KEY=VALUE")
    if a.cmd != "run" and sys.version_info < (3, 11):
        print("hub: this command needs Python 3.11 or newer, for example: uv run --python 3.12 python hub/hub.py " + a.cmd, file=sys.stderr)
        return 1
    try:
        return a.f(a)
    except HubError as e:
        print(f"hub: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
