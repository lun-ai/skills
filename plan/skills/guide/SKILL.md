---
name: guide
description: >
  Entry point for thinking a plan through before building. Use when the user wants to plan,
  stress-test, or decide something and names no specific skill ("help me think this through",
  "is this the right design", "where do I start with this idea"). Routes to the right skill in
  the `plan` family; does not do the work itself.
version: 1.0.0
---

# Planning guide

This skill only routes. Find the row the request matches, load that skill, and follow it.

| Request sounds like | Skill |
|---|---|
| Question me about this plan until it holds | `plan:grilling`, or `/plan:grill-me` (typed) |
| The same, and record decisions and terms as documents | `/plan:grill-with-docs` (typed) |
| Is this experiment well designed | `plan:grill-experiment` |
| I have a research direction and need a proposal, paper plan or design | `plan:research-ideation` |
| This idea needs several sessions to turn into a plan | `/plan:decision-mapping` (typed) |
| What other architectures could this framework, library or protocol have | `plan:framework-design-alternatives` |
| Stop and check the work in progress for blind spots | `plan:reflect` |

## Usual order

1. An open research idea: `plan:research-ideation`, then `plan:grill-experiment` on the chosen
   design, then `project:experiments` to register it and `project:hub` to run it.
2. A software idea: `plan:framework-design-alternatives` if the architecture is open, then
   `plan:grilling`, then `code:prototype` for a question only running code can answer.

## Neighbours

- `project:guide` takes over once an experiment is worth running. `project:experiments` calls
  `plan:grilling` for each new one.
- `paper:library` checks an idea for novelty against the papers the user keeps.
- `code:guide` covers work on an existing codebase.

"Typed" marks a skill that only the user can start (`disable-model-invocation`). Give the user
the command to type, or read that skill's `SKILL.md` beside this folder and follow it.

## Names in other installations

Where these skills are installed one by one instead of as this group, drop the prefix:
`plan:<name>` is `<name>`.
