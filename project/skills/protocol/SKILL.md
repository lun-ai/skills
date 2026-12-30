---
name: protocol
description: >
  Before an experiment is launched at full size, it checks that
  the setup that actually runs matches the experiment's setup requirements. The pattern: a setup
  requirement spec and a report template per experiment, a smoke run, a smoke-verifier subagent
  that fills the report from the smoke run's artifacts, a comparison that raises every mismatch as
  a CRITICAL FAILURE, and two enforcement layers (a launch guard that refuses full runs without a
  PASS verdict, and an audit when result tables are built). Reached from project:guide or
  project:experiments, by the user ("smoke test this before the full run", "verify the setup", "is this run
  consistent with the config", "add a system to the protocol"), and automatically before every
  full launch in a project that has a protocol.
---

# Experiment protocol

← `project:experiments` (the setup) → `project:hub` (the full run, stamped) · entry point: `project:guide`

The protocol catches a run whose setup differs, subtly, from its config and the user's
requirement spec. It catches this **before** the full run is paid for. The protocol was first
built for the ProClaim ICLR 2027 revision because of three such cases found after the runs:

- the configured temperature never reached the main agent's request;
- a vendored baseline hard-coded its own temperatures;
- a CLI harness ran with thinking on by default.

The protocol also serves as a persistent record: every full run carries a verdict that says
which setup was verified and against which spec.

It is a **soft verifier**. The checking is done by a subagent that reads artifacts and by a
deterministic comparison, not by intercepting the harnesses. The harnesses only have to write
evidence of what they sent.

## Components and where they live

Paths are those of the reference implementation (ProClaim repo, worktree `ProClaim-iclr2027`).
A new project keeps the same roles and may choose its own paths; record them in the README
beside the requirement files.

**A project without a protocol starts from the kit** in
[`templates/`](templates/README.md): generic
versions of `protocol.py`, `compare.py`, `request_log.py`, the two requirement files, the report
template and the smoke-verifier agent. Its README says where each file goes, what the project
still has to build (evidence, the guard calls, the audit) and how the kit differs from the
reference implementation. Propose installing it when an experiment that will launch paid or
long runs is registered in a project with no protocol; install it once the user agrees.

| Component | Path | Purpose |
|---|---|---|
| Base requirements | `experiments/configs/protocol/base_requirements.yaml` | Shared setup requirements: sampling (temperature 0, thinking off), per-model exceptions, paper source per dataset, web search off, label definitions in the prompt, error rows 0. Also per system: extra required axes, `harness_files` (the files a verdict is bound to) and `waive` (axes the system cannot expose, with the reason) |
| Experiment requirements | `experiments/configs/protocol/<experiment>.requirements.yaml` | One per experiment: `inherits: base_requirements.yaml`, the values that differ (model, CLI version), and `runs:` (the run configs it covers, per system). A config not listed is not covered |
| Report template | `experiments/configs/protocol/report_template.md` | The axes to report. Each is filled with `value` and `evidence` in one YAML `observed:` block, followed by a per-claim table and notes |
| Evidence logging | `src/proclaim/verification/request_log.py` | When `PROCLAIM_REQUEST_LOG` is set, every model call appends one JSON line: role, model, the temperature / thinking / reasoning fields actually passed, and which prompt markers (verdict definitions, required prompt lines) the request contained. Never the prompt itself |
| Smoke-verifier subagent | `.claude/agents/smoke-verifier.md` | Fills the report from the smoke run's artifacts only. A config is never evidence for what was sent, and an axis without evidence is `not_observable` |
| Comparison | `experiments/protocol/compare.py` | Resolves base → experiment → system → model exceptions. Writes the verdict (PASS / FAIL with CRITICAL FAILURES) to `results/protocol_verdicts/<key>.json` and a copy next to the report |
| Guard and binding | `experiments/protocol/protocol.py` | `require_pass()` (layer 1), the verdict key, `find_stamp()` (layer 3), and a `guard` CLI for shell launchers |
| Project README | `experiments/configs/protocol/README.md` | The workflow, as the project's own documentation |

## When it runs

- **Before every full launch** of an experiment in a project with a protocol. The guard enforces
  this. Announce the smoke step in one line and proceed.
- **When a bound file changes:** a harness file, the run config, a requirements file or a dataset
  file. The old verdict no longer matches and a new smoke run is needed.
- **When an experiment is registered** and will launch runs: write its
  `<experiment>.requirements.yaml` from the run configs during the grilling step (see
  `project:experiments`). The requirements are the user's spec, so ask before setting a
  value the user has not stated.

A smoke run is an empirical test. Post the setting block before its first command
(`../experiments/references/setting-block.md`).

## Steps

1. **Requirements.** Make sure the experiment's requirements file exists and lists every run
   config to be launched under `runs.<system>`. One launch command may not mix datasets that need
   different values of a per-dataset axis (e.g. PubMed + S2 vs S2 only); launch them separately.
2. **Smoke run.** Run the real launch command with the smoke limit (`--limit 1`; ProClaim
   `--single --limit 1`), writing to a separate output folder (e.g.
   `results/protocol_smoke/<experiment>/<system>/`).
   - The guard always allows it (at most `smoke_max_claims`, default 5, per dataset).
   - It writes `protocol_stamp.json` with status `SMOKE`.
   - Check that `request_params.jsonl` appeared next to the outputs. If it didn't, the harness
     does not log evidence yet (see "Adding a system").
3. **Report.** Run the `smoke-verifier` subagent. Give it the system, run config, experiment
   requirements file, datasets, smoke output folders and the report path, and nothing about what
   the values should be. Project agents load at session start; in the session that created the
   agent file, run a `general-purpose` subagent told to read and follow
   `.claude/agents/smoke-verifier.md`.
4. **Verdict.**

   ```bash
   python experiments/protocol/compare.py --system <s> --config <run config> \
       --datasets <d ...> --model <model> --report <report.md>
   ```

   These are CRITICAL FAILURES:
   - a mismatch;
   - a required axis that is missing or `not_observable`;
   - a requirement left unset (`null`);
   - a value with no evidence.
5. **On FAIL:** report each critical failure to the user with its evidence. **Do not edit the
   requirements, the template or the report to make it pass.** The spec is the user's, and a
   mismatch can mean the spec is wrong or the run is wrong. After the user decides, fix the side
   that is wrong and repeat from step 2. A fix to a harness or config changes the binding anyway.
6. **On PASS:** launch the full run with the same command without the limit. The guard finds the
   verdict and stamps the run `PASS` with the verdict key. Launch it through `hub.py run`: the hub copies the verdict
   and its key into the run's stamp. Cite the key in the setup file, as the source of the setup values.

## Layer 1: the launch guard

- **Where:** every entry point that launches a full run calls `require_pass(system, config,
  datasets, model, limit, out_dir, skip_reason, datasets_dir)` before doing any work. In the
  reference implementation:
  - `experiments/run_baselines_datasets.py`, which covers every baseline it dispatches;
  - `experiments/baselines/claude_code_baseline.py`;
  - `experiments/baselines/codex_baseline.py`;
  - `scripts/submit_proclaim_dataset_batch.sh`, through
    `python experiments/protocol/protocol.py guard ...` before `sbatch`.
- **What it allows:**
  - **smoke runs:** a limit at or below `smoke_max_claims`;
  - **explicit skips:** `--skip-protocol "<reason>"`, which writes the reason into the stamp and
    `run_params.json`;
  - **verified runs:** a PASS verdict whose key matches, whose dataset list covers the run, whose
    dataset hashes still match, and whose model is the run's model.

  It refuses everything else with exit code 1 and the reason.
- **Binding and expiry:** the verdict key is the sha256 of the system's `harness_files`, the run
  config, `base_requirements.yaml` and the experiment file, with dataset files hashed per dataset.
  A change to any of them requires a new smoke run; changes elsewhere in the repo do not. (The
  stricter alternative, keying on the git commit, was offered and not chosen on 2026-11-08.)
- **The stamp:** every launch writes `protocol_stamp.json` next to its outputs, with status
  `PASS` / `SMOKE` / `SKIPPED`, the verdict key and the argv.
- **Never** bypass the guard on the user's behalf. `--skip-protocol` needs the user's reason in
  their words.

## Layer 3: the table-time audit

- **Where:** the script that builds result tables calls `find_stamp()` for each table cell's run
  file (its folder or up to two parents) and lists the cells without a PASS stamp. In the
  reference implementation that is `scripts/analysis/iclr_results.py` `protocol_audit()`; the list
  goes into the audit JSON under `protocol`.
- **Modes:**
  - default: report only;
  - `--require-protocol`: refuse to write the tables.
- **Before a write-up uses new results** (the `project:checker` trigger), run the audit. Say how
  many cells come from PASS runs. Runs from before the protocol have no stamp, and that is
  reported, not hidden.
- **Converted result files:** if a pipeline converts run outputs into another file away from the
  run folder (ProClaim's per-claim folders become one JSONL), the conversion must copy
  `protocol_stamp.json` alongside it, or the audit will not find it.

## Adding a system or an experiment

- **New experiment:** copy an existing `<experiment>.requirements.yaml`, set `experiment:`, the
  differing requirements, and `runs:` for every run config.
- **New system:**
  1. add `systems.<name>` to `base_requirements.yaml`, with its extra required axes,
     `harness_files` and any `waive`;
  2. make every call path log through `request_log.log_request()`. Vendored code running in
     another venv imports it with a fallback that can never raise; a CLI harness that calls the
     model itself must write equivalent evidence (version, options, the system prompt it was
     given) into its per-claim log or transcripts;
  3. add the `require_pass()` call to its entry point;
  4. add where its evidence lives to the "Where the evidence is" list in
     `.claude/agents/smoke-verifier.md`;
  5. run one smoke run through steps 2–4.

## Lessons from the reference implementation

- **"Configured" is not "sent".** Check request bodies or per-call logs, never a config.
- **Model exceptions belong in the spec,** not in ad-hoc flags. Claude Opus 5.5 rejects
  `temperature` and cannot disable thinking. Claude Code silently ignores `--thinking disabled`
  on it, and its bundled CLI 2.1.126 is rejected (Opus 5.5 needs ≥ 2.1.280).
- **A harness version change** can add tools (Claude Code 2.1.319's `ToolSearch`, a
  schema-loading internal) and change behaviour. Record the version as an axis.
- **The smoke-verifier must report disagreements across calls** as such (e.g. "0.0 on 11 calls,
  absent on 1"), so that the comparison fails rather than an average hiding it.
- **Present the design before building.** On 2026-11-08 an unrequested capture-and-gate build
  was removed, and this design was agreed with the user first.
