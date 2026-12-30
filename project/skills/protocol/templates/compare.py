"""Compare a filled-in smoke protocol report with the setup requirements and write the verdict.

  python compare.py --system <system> --config <run config> \\
      --datasets <dataset ...> --model <model id> --report <protocol_report.md>

Reads the ```yaml block under "## Observed" (observed.<axis>.value / .evidence), resolves the
requirements (base_requirements.yaml + the experiment file that lists this config + model
exceptions), and checks every required axis. These are CRITICAL FAILURES: a mismatch, a required
axis that is missing or `not_observable`, a requirement left unset (null), and a value with no
evidence. The verdict (PASS / FAIL) goes to <verdicts_dir>/<key>.json and next to the report,
bound to the system's harness files, the run config, the requirement files and the datasets.
Exit code 0 only on PASS.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import protocol as P  # noqa: E402

NOT_OBS = "not_observable"


def observed_block(report: Path) -> dict:
    m = re.search(r"## Observed.*?```yaml\n(.*?)```", report.read_text(), re.S)
    if not m:
        raise SystemExit(f"compare: no ```yaml block under '## Observed' in {report}")
    return (yaml.safe_load(m.group(1)) or {}).get("observed") or {}


def same(want, have) -> bool:
    if isinstance(want, bool) or isinstance(have, bool):
        return want is have or str(want).lower() == str(have).lower()
    if isinstance(want, (int, float)):
        try:
            return float(have) == float(want)
        except (TypeError, ValueError):
            return False
    return str(want).strip().lower() == str(have).strip().lower()


def is_choice(want) -> bool:
    return isinstance(want, dict) and set(want) == {"one_of"}


def matches(want, have) -> bool:
    if is_choice(want):
        return any(same(w, have) for w in want["one_of"])
    return same(want, have)


def unobserved(have) -> bool:
    return have is None or str(have).strip() in ("", NOT_OBS)


def compare(req: dict, obs: dict) -> tuple[list[str], list[str]]:
    failures, notes = [], []
    for axis, want in req.items():
        entry = obs.get(axis)
        have = entry.get("value") if isinstance(entry, dict) else entry
        ev = entry.get("evidence") if isinstance(entry, dict) else None
        bad = []
        if want is None:
            bad.append(
                f"{axis}: requirement unset in the spec (set it in the experiment requirements)"
            )
        elif entry is None:
            bad.append(f"{axis}: not reported")
        elif unobserved(have):
            bad.append(f"{axis}: not observable ({ev or 'no evidence given'})")
        elif isinstance(want, dict) and not is_choice(want):  # per-dataset axis
            if not isinstance(have, dict):
                bad.append(f"{axis}: expected a per-dataset mapping {want}, got {have!r}")
            else:
                for ds, w in want.items():
                    if w is None:
                        bad.append(f"{axis}[{ds}]: requirement unset in the spec for this dataset")
                    elif ds not in have or unobserved(have[ds]):
                        bad.append(f"{axis}[{ds}]: not reported")
                    elif not matches(w, have[ds]):
                        bad.append(f"{axis}[{ds}]: observed {have[ds]!r}, required {w!r} ({ev})")
        elif not matches(want, have):
            bad.append(f"{axis}: observed {have!r}, required {want!r} ({ev})")
        if not bad and ev in (None, ""):
            bad.append(f"{axis}: no evidence cited")
        failures += bad
    for axis in sorted(set(obs) - set(req)):
        notes.append(f"{axis}: reported, not required")
    return failures, notes


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--system", required=True)
    ap.add_argument("--config", required=True)
    ap.add_argument("--datasets", nargs="+", required=True)
    ap.add_argument("--model", default="", help="model id; leave out for a run that calls no model")
    ap.add_argument("--report", type=Path, required=True)
    ap.add_argument("--datasets-dir", default=None)
    a = ap.parse_args()

    exp = P.find_experiment(a.system, a.config)
    if exp is None:
        raise SystemExit(
            f"compare: {a.config} is not listed under runs.{a.system} in any requirements file"
        )
    model = P.short_model(a.model)
    req = P.resolve(a.system, exp, model, a.datasets)
    failures, notes = compare(req, observed_block(a.report))
    ds_hashes = P.dataset_hashes(a.datasets, a.datasets_dir)
    failures += [
        f"dataset {d}: file or folder not found, so the verdict cannot be bound to it"
        for d in a.datasets
        if d not in ds_hashes
    ]
    b = P.binding(a.system, a.config, exp)
    verdict = {
        "status": "PASS" if not failures else "FAIL",
        "system": a.system,
        "experiment": P.rel(exp),
        "config": P.rel(a.config),
        "model": model,
        "datasets": ds_hashes,
        "report": P.rel(a.report),
        "requirements": req,
        "critical_failures": failures,
        "notes": notes,
        "key": b["key"],
        "bound_files": b["files"],
        "time": datetime.now(timezone.utc).isoformat(),
    }
    out = P.verdicts_dir()
    out.mkdir(parents=True, exist_ok=True)
    # The key binds files, not datasets: a PASS adds its datasets to an earlier PASS for the same
    # key (one smoke run per dataset group); a FAIL replaces the stored verdict and blocks every launch.
    prev = P.load_verdict(b["key"])
    if (
        verdict["status"] == "PASS"
        and prev
        and prev.get("status") == "PASS"
        and prev.get("model") == model
    ):
        verdict["datasets"] = {**prev.get("datasets", {}), **verdict["datasets"]}
        verdict["reports"] = sorted(
            set(prev.get("reports", [prev.get("report")])) | {verdict["report"]}
        )
    (out / f"{b['key']}.json").write_text(json.dumps(verdict, indent=1))
    (a.report.parent / "protocol_verdict.json").write_text(json.dumps(verdict, indent=1))

    name = exp.name.removesuffix(".requirements.yaml")
    print(f"Protocol verdict: {a.system} / {name}: {verdict['status']}  (key {b['key'][:12]})")
    for f in failures:
        print(f"  CRITICAL FAILURE  {f}")
    for n in notes:
        print(f"  note              {n}")
    sys.exit(0 if not failures else 1)


if __name__ == "__main__":
    main()
