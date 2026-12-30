---
name: guide
description: >
  Entry point for showing something as a picture or page. Use when the user wants a visual and
  names no format or skill ("draw this", "make a chart of this", "show me visually"). Routes to
  the right skill in the `visual` family, or to the figure and slide skills in `nature` and
  `darkroom`; does not do the work itself.
version: 1.0.0
---

# Visual guide

This skill only routes. Find the row the request matches, load that skill, and follow it.

| Request sounds like | Skill |
|---|---|
| Explain this answer, comparison or diagnosis as a page | `visual:answer-me-with-html` |
| An editable diagram of a workflow, architecture or repository | `visual:excalidraw-diagram` |
| Data as polished HTML charts or a full report | `visual:lieflat-charts` |
| A figure for a manuscript | `nature:figure` |
| Slides, a blog post or a video | `darkroom:slides`, `darkroom:blog`, `darkroom:video` |
| The map of an older research dashboard | `research-dashboard`, which renders it with `visual:answer-me-with-html` |

## Names in other installations

Where these skills are installed one by one instead of as this group, drop the prefix:
`visual:<name>` is `<name>`.
