# Experiment protocol kit

Generic versions of the files behind the experiment protocol
([../../skills/experiment-protocol/SKILL.md](../../skills/experiment-protocol/SKILL.md)), taken
from the reference implementation (ProClaim repo, worktree `ProClaim-iclr2027`) with the
project-specific parts removed. Copy them into a project, then fill in what only the project
knows.

## Where each file goes

The paths are defaults. A project may choose others; record them in the dashboard's
cross-cutting notes. If the requirement files do not live in `experiments/configs/protocol/`,
set `PROTOCOL_SPEC_DIR` (relative to the project root) wherever the scripts run.

| File here | Copy to | Then |
|---|---|---|
| `protocol.py` | `experiments/protocol/protocol.py` | Nothing. Needs PyYAML (`uv add pyyaml`) |
| `compare.py` | `experiments/protocol/compare.py` | Nothing. Must sit beside `protocol.py` |
| `request_log.py` | inside the project's package | Set `FIELDS` for the provider API, register prompt markers, call `log_request()` before every model call |
| `base_requirements.yaml` | `experiments/configs/protocol/base_requirements.yaml` | Set the project settings, the shared axes and one `systems:` entry per launchable system |
| `experiment.requirements.yaml` | `experiments/configs/protocol/<experiment>.requirements.yaml` | One copy per experiment, renamed. Do not leave the unrenamed template in the folder |
| `report_template.md` | `experiments/configs/protocol/report_template.md` | Make the `observed:` axes match `requirements:` in the base file |
| `smoke-verifier.md` | `.claude/agents/smoke-verifier.md` | Fill in "Where the evidence is" for every system |

Also write a short `README.md` beside the requirement files that states the project's own
launch commands for the four steps (smoke run, report, verdict, full run).

## What the project still has to build

1. **Evidence.** Every system must write, during a run, artifacts that show each required axis.
   `request_log.py` covers model-call parameters and prompt markers. Anything else (which data
   source was used, how many steps ran, a tool version) needs its own log line or output field.
   Set `PROTOCOL_REQUEST_LOG=<output folder>/request_params.jsonl` in the launcher.
2. **The guard call (layer 1).** At the top of every entry point that can launch a full run:

   ```python
   from protocol import require_pass   # experiments/protocol on sys.path
   require_pass(system, config_path, datasets, model, limit, out_dir, skip_reason)
   ```

   Shell launchers call `python experiments/protocol/protocol.py guard --system ... --config ...
   --datasets ... [--limit N] [--out-dir ...]` before `sbatch` and stop on exit code 1. Give
   each entry point a `--limit` option (items per dataset) and a `--skip-protocol "<reason>"`
   option that is passed through as `skip_reason`.
3. **The table-time audit (layer 3).** In the script that builds result tables:

   ```python
   from protocol import find_stamp
   unverified = [cell for cell, run_file in cells.items()
                 if (find_stamp(run_file) or {}).get("status") != "PASS"]
   ```

   Report the list by default, and refuse to write the tables under a `--require-protocol`
   option. If a pipeline converts run outputs into a file outside the run folder, copy
   `protocol_stamp.json` beside the converted file.
4. **One smoke run through the four steps** for each system, to show the evidence is enough.

## Differences from the reference implementation

- **Settings moved into `base_requirements.yaml`:** `verdicts_dir`, `datasets_dir`,
  `dataset_path` and `smoke_max_items` (ProClaim: `smoke_max_claims`, with the paths fixed in
  code).
- **The project root is found, not assumed:** `PROTOCOL_ROOT`, or the nearest folder above the
  script or the working directory that contains the spec folder.
- **Named per-dataset tables:** `{by_dataset: <name>}` reads `dataset_tables.<name>` (ProClaim
  had the single table `search_by_dataset`).
- **`{one_of: [...]}` is checked.** The ProClaim base file documents it, but its `compare.py`
  does not implement it.
- **Datasets:** a dataset may be a folder (every file under it is hashed), and
  `dataset_path: null` turns dataset binding off. A dataset whose file is missing is a critical
  failure at comparison time (ProClaim left it out of the verdict without a message).
- **Model is optional,** for experiments that call no model. A PASS for one model no longer
  adds its datasets to a stored PASS for another model.
- **Evidence logging:** the environment variable is `PROTOCOL_REQUEST_LOG`, and prompt markers
  are registered by the project with `register_markers()`.

## Checked

Run end to end in a throwaway project on 2026-11-30: full launch refused without a verdict;
smoke run allowed and stamped; FAIL on a mismatch, on missing evidence, on an unset per-dataset
requirement and on a missing dataset file; full launch refused after a FAIL; PASS, then full
launch allowed and stamped; refused for an uncovered dataset, for another model, after a dataset
change and after a harness-file change; a second PASS adds its dataset; skip recorded with its
reason; `find_stamp()` from a nested file; request log lines with markers. Not run against a
real model harness.
