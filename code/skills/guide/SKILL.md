---
name: guide
description: >
  Entry point for design work on a codebase. Use when the user wants to improve a codebase's
  structure or try out a design in code and names no specific skill ("this code is hard to
  change", "try this out quickly"). Routes to the right skill in the `code` family; does not do
  the work itself.
version: 1.0.0
---

# Codebase guide

This skill only routes. Find the row the request matches, load that skill, and follow it.

| Request sounds like | Skill |
|---|---|
| Try the logic or the look before building it properly | `/code:prototype` (typed) |
| Find where the architecture causes friction | `/code:improve-codebase-architecture` (typed) |
| Set up the issue tracker, triage labels and domain docs for a repository | `/code:setup-matt-pocock-skills` (typed, once per repository) |

## Neighbours

- `plan:framework-design-alternatives` compares architectures before any code exists.
- `plan:grilling` settles a design. `code:improve-codebase-architecture` runs it on the
  refactor the user picks.

"Typed" marks a skill that only the user can start (`disable-model-invocation`). Give the user
the command to type, or read that skill's `SKILL.md` beside this folder and follow it.

## Names in other installations

Where these skills are installed one by one instead of as this group, drop the prefix:
`code:<name>` is `<name>`.
