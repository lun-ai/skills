---
name: guide
description: >
  Entry point for running work on a cluster or reaching a model through a gateway. Use when the
  user needs compute or model access and names no specific skill ("run this on the cluster",
  "which GPU can I get", "how do I call a model from here"). Routes to the right skill in the
  `infra` family; does not do the work itself.
version: 1.0.0
---

# Compute and gateway guide

This skill only routes. Find the row the request matches, load that skill, and follow it.

| Request sounds like | Skill |
|---|---|
| Write or review a Slurm launcher or job script | `infra:slurm` |
| Which GPUs are free, and when would my job start | `infra:slurm-gpu-probe` |
| Call a model through the EMBL-EBI AI gateway; keys, budgets, errors | `infra:switchboard` |
| Leave the magpie gateway and recover the sessions it stranded | `infra:magpie-switch-back` |

## Usual order for a GPU job

`infra:slurm-gpu-probe` to choose the GPU type and count, then `infra:slurm` to write the job.
If the job belongs to a registered experiment, launch it through the hub (`project:hub`, "Run"): the stamp
records the job ID.

## Names in other installations

Where these skills are installed one by one instead of as this group, drop the prefix:
`infra:<name>` is `<name>`.
