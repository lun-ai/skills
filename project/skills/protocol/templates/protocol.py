"""Experiment protocol: requirement resolution, verdict binding and the launch guard.

Flow (see the README next to the requirement files):
  smoke run (at most `smoke_max_items` per dataset; always allowed)
    -> the smoke-verifier subagent fills report_template.md from the run's artifacts
    -> compare.py checks the report against the resolved requirements and writes a verdict
       (PASS / FAIL with CRITICAL FAILURES) to the verdicts folder
    -> a full launch calls require_pass(), which refuses unless a PASS verdict exists for the
       same system, run config, requirement files, harness files, model and datasets.
A verdict expires when any of those files changes (not on unrelated repo changes).
Every launch writes protocol_stamp.json next to its outputs; find_stamp() lets the script that
builds result tables list the cells whose run has no PASS stamp.

Project settings live in base_requirements.yaml (verdicts_dir, datasets_dir, dataset_path,
smoke_max_items). The folder holding the requirement files is PROTOCOL_SPEC_DIR, relative to the
project root (default experiments/configs/protocol). The project root is PROTOCOL_ROOT, or the
nearest folder above this file (or above the working directory) that contains the spec folder.

Needs PyYAML.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

SPEC_REL = os.environ.get("PROTOCOL_SPEC_DIR", "experiments/configs/protocol")
BASE_NAME = "base_requirements.yaml"
STAMP = "protocol_stamp.json"
UNBOUND = "unbound"


class ProtocolError(SystemExit):
    pass


def _find_root() -> Path:
    env = os.environ.get("PROTOCOL_ROOT")
    if env:
        return Path(env).resolve()
    here, cwd = Path(__file__).resolve(), Path.cwd().resolve()
    for p in [*here.parents, cwd, *cwd.parents]:
        if (p / SPEC_REL / BASE_NAME).is_file():
            return p
    raise ProtocolError(
        f"protocol: no {SPEC_REL}/{BASE_NAME} above {here} or {cwd}; "
        f"set PROTOCOL_ROOT or PROTOCOL_SPEC_DIR"
    )


ROOT = _find_root()
SPEC_DIR = ROOT / SPEC_REL
BASE = SPEC_DIR / BASE_NAME


def sha(path) -> str:
    """sha256 of a file, or of every file (relative name and content) under a folder."""
    p = Path(path)
    if p.is_dir():
        h = hashlib.sha256()
        for f in sorted(x for x in p.rglob("*") if x.is_file()):
            h.update(str(f.relative_to(p)).encode())
            h.update(hashlib.sha256(f.read_bytes()).digest())
        return h.hexdigest()
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rel(path) -> str:
    p = Path(path).resolve()
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        return str(p)


def load_yaml(path) -> dict:
    return yaml.safe_load(Path(path).read_text()) or {}


def merge(a: dict, b: dict) -> dict:
    out = copy.deepcopy(a)
    for k, v in (b or {}).items():
        out[k] = (
            merge(out[k], v)
            if isinstance(v, dict) and isinstance(out.get(k), dict)
            else copy.deepcopy(v)
        )
    return out


def short_model(model: str | None) -> str:
    """Model id without a provider prefix (`provider/model` -> `model`)."""
    return (model or "").split("/")[-1]


def verdicts_dir() -> Path:
    return ROOT / load_yaml(BASE).get("verdicts_dir", "results/protocol_verdicts")


def experiment_files() -> list[Path]:
    return sorted(SPEC_DIR.glob("*.requirements.yaml"))


def find_experiment(system: str, config: str) -> Path | None:
    """The experiment requirements file whose `runs.<system>` lists this config."""
    target = rel(config)
    for f in experiment_files():
        runs = (load_yaml(f).get("runs") or {}).get(system) or []
        if target in {rel(ROOT / r) for r in runs}:
            return f
    return None


def resolve(system: str, experiment_file: Path, model: str, datasets: list[str]) -> dict:
    """Requirements for one system / model / dataset set: base -> base system -> experiment ->
    experiment system -> first matching model exception; waived axes dropped; per-dataset values
    expanded to {dataset: value}."""
    base = load_yaml(BASE)
    exp = load_yaml(experiment_file)
    if system not in (base.get("systems") or {}):
        raise ProtocolError(f"protocol: unknown system {system!r} ({BASE_NAME} systems)")
    base_sys = base["systems"][system] or {}
    exp_sys = (exp.get("systems") or {}).get(system) or {}
    req = merge(base.get("requirements") or {}, base_sys.get("requirements") or {})
    req = merge(req, exp.get("requirements") or {})
    req = merge(req, exp_sys.get("requirements") or {})
    for ex in base.get("model_exceptions") or []:
        if re.search(ex["match"], model or ""):
            req.update({k: v for k, v in ex.items() if k != "match"})
            break
    for k in list(base_sys.get("waive") or []) + list(exp_sys.get("waive") or []):
        req.pop(k, None)
    tables = base.get("dataset_tables") or {}
    for k, v in list(req.items()):
        if isinstance(v, dict) and "by_dataset" in v:
            table = (
                tables.get(v["by_dataset"], {})
                if isinstance(v["by_dataset"], str)
                else v["by_dataset"]
            )
            req[k] = {d: table.get(d) for d in datasets}
    return req


def binding(system: str, config: str, experiment_file: Path) -> dict:
    """Files the verdict is bound to, with their sha256; `key` hashes them all."""
    base = load_yaml(BASE)
    harness = (base["systems"][system] or {}).get("harness_files") or []
    files = [BASE, experiment_file, Path(config)] + [ROOT / f for f in harness]
    hashes = {rel(f): sha(f) for f in files}
    key = hashlib.sha256(json.dumps([system, hashes], sort_keys=True).encode()).hexdigest()
    return {"key": key, "files": hashes}


def dataset_hashes(datasets: list[str], datasets_dir: str | None = None) -> dict:
    """sha256 per dataset file or folder. A dataset whose path does not exist is left out, which
    compare.py and the guard both report. `dataset_path: null` in the base file binds no dataset
    content (every dataset maps to "unbound")."""
    base = load_yaml(BASE)
    pattern = base.get("dataset_path", "{dataset}.csv")
    if pattern is None:
        return {ds: UNBOUND for ds in datasets}
    d = Path(datasets_dir or base.get("datasets_dir", "datasets"))
    d = d if d.is_absolute() else ROOT / d
    return {
        ds: sha(d / pattern.format(dataset=ds))
        for ds in datasets
        if (d / pattern.format(dataset=ds)).exists()
    }


def load_verdict(key: str) -> dict | None:
    p = verdicts_dir() / f"{key}.json"
    return json.loads(p.read_text()) if p.exists() else None


def write_stamp(out_dir, stamp: dict) -> None:
    if out_dir is None:
        return
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / STAMP).write_text(json.dumps(stamp, indent=1))


def require_pass(
    system: str,
    config: str | None,
    datasets: list[str],
    model: str | None,
    limit: int | None,
    out_dir=None,
    skip_reason: str | None = None,
    datasets_dir: str | None = None,
) -> dict:
    """Launch guard. Call it at the top of every entry point that can launch a full run.
    Returns the stamp written next to the outputs; raises ProtocolError (exit code 1) when a
    full run has no matching PASS verdict. `limit` is the number of items per dataset (None or 0
    means a full run)."""
    base = load_yaml(BASE)
    stamp = {
        "system": system,
        "config": rel(config) if config else None,
        "datasets": datasets,
        "model": model,
        "limit": limit,
        "time": datetime.now(timezone.utc).isoformat(),
        "argv": sys.argv,
    }
    if skip_reason:
        stamp.update(status="SKIPPED", reason=skip_reason)
        print(
            f"protocol: check skipped by request ({skip_reason}); recorded in {STAMP}",
            file=sys.stderr,
        )
        write_stamp(out_dir, stamp)
        return stamp
    if limit and int(limit) <= int(base.get("smoke_max_items", 5)):
        stamp.update(status="SMOKE")
        write_stamp(out_dir, stamp)
        return stamp

    def refuse(why: str):
        raise ProtocolError(
            f"protocol: full launch refused: {why}\n"
            f"  Run the smoke run first (the same command with the smoke limit), have the "
            f"smoke-verifier subagent fill the report, then run compare.py; "
            f"or pass the skip option with the user's reason."
        )

    if not config:
        refuse(
            "no run config given; a protocol run needs a run config listed in an experiment's requirements"
        )
    exp = find_experiment(system, config)
    if exp is None:
        refuse(
            f"{rel(config)} is not listed under runs.{system} in any {SPEC_REL}/*.requirements.yaml"
        )
    b = binding(system, config, exp)
    v = load_verdict(b["key"])
    if v is None:
        refuse(f"no verdict for this setup (key {b['key'][:12]}; files {sorted(b['files'])})")
    if v.get("status") != "PASS":
        refuse(f"verdict {b['key'][:12]} is {v.get('status')}: {v.get('critical_failures')}")
    missing = [d for d in datasets if d not in v.get("datasets", {})]
    if missing:
        refuse(f"the PASS verdict covers {sorted(v.get('datasets', {}))}, not {missing}")
    now = dataset_hashes(datasets, datasets_dir)
    changed = [d for d in datasets if v["datasets"].get(d) != now.get(d)]
    if changed:
        refuse(f"dataset changed or missing since the smoke run: {changed}")
    if v.get("model") != short_model(model):
        refuse(f"the PASS verdict is for model {v.get('model')!r}, not {model!r}")
    stamp.update(status="PASS", verdict_key=b["key"], verdict_report=v.get("report"))
    write_stamp(out_dir, stamp)
    return stamp


def find_stamp(run_file) -> dict | None:
    """The protocol stamp of the run that wrote `run_file` (its folder or up to two parents).
    For the table-time audit: a cell whose stamp is missing or not PASS is listed."""
    p = Path(run_file).resolve()
    for d in [p.parent, p.parent.parent, p.parent.parent.parent]:
        s = d / STAMP
        if s.exists():
            return json.loads(s.read_text())
    return None


def _cli() -> None:
    """`protocol.py guard ...` for shell launchers: call it before sbatch and stop on exit 1."""
    import argparse

    ap = argparse.ArgumentParser(prog="protocol.py guard")
    ap.add_argument("action", choices=["guard"])
    ap.add_argument("--system", required=True)
    ap.add_argument("--config", required=True)
    ap.add_argument("--datasets", nargs="+", required=True)
    ap.add_argument("--model", default=None, help="default: llm.model or model from the config")
    ap.add_argument("--limit", type=int, default=None, help="items per dataset; unset = full run")
    ap.add_argument("--out-dir", default=None)
    ap.add_argument("--skip-protocol", default=None, metavar="REASON")
    ap.add_argument("--datasets-dir", default=None)
    a = ap.parse_args()
    cfg = load_yaml(a.config)
    model = a.model or (cfg.get("llm") or {}).get("model") or cfg.get("model") or ""
    stamp = require_pass(
        a.system, a.config, a.datasets, model, a.limit, a.out_dir, a.skip_protocol, a.datasets_dir
    )
    print(f"protocol: {stamp['status']} ({a.system}, {rel(a.config)})")


if __name__ == "__main__":
    _cli()
