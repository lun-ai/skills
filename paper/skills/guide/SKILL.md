---
name: guide
description: >
  Single entry point for research-paper work. Use first whenever the user asks for help
  with a paper or manuscript without naming a specific skill ("help with my paper",
  "update the paper", "get the paper ready for submission", "which skill do I use for
  X"), or when a task spans several stages (set up the build, draft, polish, figures,
  regenerate and audit numbers, review, rebuttal). Routes to the right skill in the
  `paper` and `nature` families; does not do the work itself.
version: 1.1.0
---

# Paper guide

This skill only routes. Find the stage the request belongs to, load that skill, and follow
it. If a request spans stages, run them in the order of the table.

## Before routing

1. Look for a repo-specific manuscript skill in `.claude/skills/` of the repository. If one
   exists it supplies paths and the pipeline command; load it together with
   `paper:pipeline`, which it extends.
2. If the project has a `hub/` folder, its numbers come from `project:hub`. Run `project:checker` on
   each experiment before a section describes its setup. `project:guide` covers everything before
   the paper: experiments, runs and results.

## Stage to skill

| Stage | Request sounds like | Skill |
|---|---|---|
| Read and collect | summarise this paper; what is this paper about | `paper:summarizer` |
| | add to my library; what do I have on X; is this idea already covered | `paper:library` |
| | search the literature; verify or format references | `nature:academic-search`, `nature:citation` |
| Build and check the paper | set up the paper repo; add a number, table or figure; update the paper with new results; check every number and the wording; typos, cross-references | `paper:pipeline` |
| Draft | write or restructure a section of an ML/CV/NLP paper | `paper:writing` |
| | write or restructure a section for a Nature-family journal | `nature:writing` |
| Polish | tighten prose, translate, fix LaTeX layout | `nature:polishing` (journal), `paper:writing` (ML venue) |
| Figures and data | submission-grade multi-panel figure | `nature:figure` |
| | data availability statement, repository plan | `nature:data` |
| | dataset statistics or a dataset section computed from the files | `dataset-card` |
| Review before submission | simulate a reviewer for a named conference or journal | `paper:reviewer` |
| | simulate Nature-style referees | `nature:reviewer` |
| Respond | rebuttal or point-by-point response letter | `nature:response` |
| Present | slides, blog post or video from the paper | `nature:paper2ppt`, `darkroom:slides`, `darkroom:blog`, `darkroom:video` |

## Names in other installations

The grouped names above (`paper:<name>`, `nature:<name>`) apply where this repository is
installed as plugin folders. Where the same skills are installed one by one they keep
flat names. If a grouped name is not available in the session, look for the flat one:

| Grouped | Flat |
|---|---|
| `paper:writing` | `ai-paper-writing` |
| `paper:reviewer` | `ai-paper-reviewer` |
| `paper:pipeline` | `programmatic-manuscript-pipeline` and `paper-manuscript` (two older skills, now one) |
| `paper:summarizer` | `paper-summarizer` |
| `paper:library` | `paper-library` |
| `nature:<name>` | `nature-<name>` |
