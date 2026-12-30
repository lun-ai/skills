# Smoke protocol report: {system} / {experiment}

Filled in by the `smoke-verifier` subagent from the smoke run's artifacts only. `compare.py`
reads the YAML block under "Observed" and checks it against the resolved requirements. A
mismatch, a required axis left `not_observable`, and a value with no evidence are each a
CRITICAL FAILURE that blocks the full launch.

- **System:** {system}
- **Experiment:** {experiment} (`{experiment}.requirements.yaml`)
- **Run config:** {config}
- **Datasets in the smoke run:** {datasets}
- **Smoke output folders:** {run_dirs}
- **Filled in:** <date, agent>

## Observed

One entry per axis. `value` is what the run actually did, read from an artifact. `evidence` is
the artifact path, with the line or field that shows it. A config file is never evidence for
what was sent. Write `value: not_observable` with a one-line reason when no artifact records the
axis. Per-dataset axes take a mapping `{dataset: value}`.

Keep the axes below in step with `requirements:` in `base_requirements.yaml`.

```yaml
observed:
  model:             {value: , evidence: }   # model id the run reports having used
  temperature_sent:  {value: , evidence: }   # number, or "absent"
  thinking:          {value: , evidence: }   # "off" or "model_default"
  error_rows:        {value: , evidence: }   # count of rows with an error
  # system-specific axes, from the system's `requirements` in base_requirements.yaml
```

## Per-item summary

| Dataset | Item | Expected | Output | Cost | Steps | Notes |
|---|---|---|---|---|---|---|

## Notes

Anything the requirements do not cover but a reader should know before the full run: retries,
dropped parameters, unexpected tools, unusually short or long runs.
