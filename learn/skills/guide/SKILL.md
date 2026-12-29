---
name: guide
description: >
  Entry point for learning a topic. Use when the user wants to understand, practise or prepare
  for something and names no specific skill ("teach me X", "I need to get up to speed on X",
  "help me prepare"). Routes to the right skill in the `learn` family; does not do the work
  itself.
version: 1.0.0
---

# Learning guide

This skill only routes. Find the row the request matches, load that skill, and follow it.

| Request sounds like | Skill |
|---|---|
| Give me the lay of the land on a new field, quickly | `learn:flyover` |
| Explain one concept with a story | `learn:explain-concept` |
| I want to understand it by building it myself | `learn:AI-mental-gym` |
| Turn that build into a checklist first | `learn:AI-mental-gym-checklist` |
| I have an interview or assessment on a date | `learn:cornerman` |

## Usual order

`learn:flyover` gives breadth and ends with a list for deep dives. Take a deep dive with
`learn:AI-mental-gym`, which calls `learn:AI-mental-gym-checklist` when the project has no
checklist.

## Neighbours

- `paper:summarizer` and `nature:reader` are for understanding one paper.
- `visual:answer-me-with-html` explains how something works as a page.

## Names in other installations

Where these skills are installed one by one instead of as this group, drop the prefix:
`learn:<name>` is `<name>`.
