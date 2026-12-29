---
name: guide
description: >
  Entry point for working on skills themselves. Use when the user wants to find, write, fix,
  group or list skills and names no specific skill ("is there a skill for X", "tidy my skills",
  "this skill misfired"). Routes to the right skill in the `skillkit` family; does not do the
  work itself.
version: 1.0.0
---

# Skill tooling guide

This skill only routes. Find the row the request matches, load that skill, and follow it.

| Request sounds like | Skill |
|---|---|
| Is there a skill for this | `skillkit:find-skills` |
| Write or restructure a skill | `/skillkit:writing-great-skills` (typed; a reference) |
| A skill just went wrong, fix it | `skillkit:skill-improver`, only when the user asks for it |
| A skill was added, moved, renamed or removed | `skillkit:update-skills-readme` |

## Grouping skills in this repository

Skills with a shared purpose live in one family folder:

- `<family>/.claude-plugin/plugin.json` names the family.
- `<family>/skills/<name>/SKILL.md` holds each skill, invoked as `<family>:<name>`.
- `<family>/skills/guide/SKILL.md` is the entry point: a table from request to skill, the usual
  order, and the neighbouring families.

A new skill goes into the family it fits. Add its row to that family's guide, then run
`skillkit:update-skills-readme`. Refer to other skills by their full `<family>:<name>`.

## Names in other installations

Where these skills are installed one by one instead of as this group, drop the prefix:
`skillkit:<name>` is `<name>`.
