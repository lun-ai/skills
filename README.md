# Skills: Research Paper Writing

## Repository Overview

This repository currently provides **62 skills**, organized into the
following groups. Each skill is a self-contained package: its directory
contains a `SKILL.md` with the core workflow and usage rules, plus any
supporting `references/`.

Related skills are grouped as plugin families. Each family folder holds
`.claude-plugin/plugin.json` and one skill per `skills/<name>/` folder. Claude Code loads
such a folder as a group, so its skills are invoked with a prefix (`plan:grilling`,
`paper:pipeline`, ...) and can be enabled or disabled together.

| Family | Start from | For |
|---|---|---|
| `project` | `project:guide` | Research projects: experiments, stamped runs, and one results hub that feeds the blog and the paper |
| `paper` | `paper:guide` | Papers and manuscripts, from reading to rebuttal; also routes to `nature` |
| `nature` | `paper:guide` | Nature-family writing, figures, citations and response letters |
| `darkroom` | [its README](./darkroom/README.md) | Blog posts, slides and videos about the user's own work |
| `plan` | `plan:guide` | Interviews, decision maps and ideation before building |
| `learn` | `learn:guide` | Understanding a topic or preparing for an interview |
| `visual` | `visual:guide` | Explainer pages, diagrams and chart reports |
| `code` | `code:guide` | Prototypes and codebase architecture |
| `skillkit` | `skillkit:guide` | Finding, writing and fixing skills |
| `infra` | `infra:guide` | Slurm, GPUs and AI gateways |

`media` (web publishing, formerly `blog`) stands alone and routes to sub-skills of its own.
`research-dashboard` only serves older projects that still keep a `DASHBOARD.md`.
`dataset-card`, `handoff` and `obsidian-vault` are single skills. For the skills moved out of
the top level, the old name is the part after the colon; `paper:guide` lists the shortened
paper names.

<!-- SKILLS-CATALOG:START -->
### Learning

| Skill | Description |
|---|---|
| [learn:guide](./learn/skills/guide/) | Entry point for learning a topic: breadth, one concept, building it yourself, or interview preparation. |
| [learn:AI-mental-gym](./learn/skills/AI-mental-gym/) | Guide hands-on coding reps for any build-from-scratch topic via concept briefs, gap-fill skeletons, and critique — without giving away solutions. |
| [learn:AI-mental-gym-checklist](./learn/skills/AI-mental-gym-checklist/) | Generate a phased CHECKLIST.md of gym-able build items and depth-checkpoint questions for a new build-from-scratch learning project. |
| [learn:cornerman](./learn/skills/cornerman/) | Prepare for a specific technical interview from its spec: a time-budgeted prep checklist, then timed mock rounds, drills and warm-ups with feedback. |
| [learn:explain-concept](./learn/skills/explain-concept/) | Explain a complex or technical concept in an easy-to-understand way using a fable or toy story. |
| [learn:flyover](./learn/skills/flyover/) | Get a fast high-level view of an unfamiliar topic: map its key concepts, explain each in your own words, and get corrected. |

### Writing & Polishing

| Skill | Description |
|---|---|
| [paper:guide](./paper/skills/guide/) | Entry point for paper work: maps each stage (read, build, draft, polish, audit, review, respond) to the skill that covers it. |
| [paper:writing](./paper/skills/writing/) | Rewrite ML/CV/NLP papers section-by-section for clarity, flow, and reviewer-facing presentation, with claim-evidence checks. |
| [nature:polishing](./nature/skills/polishing/) | Polish, restructure, or translate academic prose into Nature-leaning English, plus LaTeX layout/typesetting fixes. |
| [nature:writing](./nature/skills/writing/) | Draft or restructure Nature-style manuscript sections (abstract, intro, methods, etc.) from claims, results, and notes. |
| [media](./media/) | Web publishing suite (blogs, SEO, social) from [claude-blog](https://github.com/AgriciDaniel/claude-blog) (MIT): one `/media` entry routing to 31 bundled sub-skills (write, rewrite, analyze, SEO/GEO, schema, translate, audit, ...) under `media/skills/`. For posts about your own research use `darkroom:blog`. |

### Reviewing & Feedback

| Skill | Description |
|---|---|
| [paper:reviewer](./paper/skills/reviewer/) | Simulate a venue-calibrated peer reviewer: numeric scores (novelty/clarity/soundness/impact), strengths/weaknesses, and a revision roadmap. |
| [nature:response](./nature/skills/response/) | Draft, audit, or revise point-by-point reviewer response letters and rebuttals for Nature-family manuscript revisions. |
| [nature:reviewer](./nature/skills/reviewer/) | Simulate 3 Nature-style referee reports plus a cross-review synthesis, grounded in Nature's official editorial criteria. |

### Literature, Reading & Citation

| Skill | Description |
|---|---|
| [nature:academic-search](./nature/skills/academic-search/) | Multi-source literature search, citation verification, and reference management (PubMed, CrossRef, arXiv, Scopus, BibTeX/RIS conversion). |
| [nature:citation](./nature/skills/citation/) | Add strict Nature/CNS-family citations to manuscript text, splitting passages into segments and exporting reference-manager files. |
| [nature:reader](./nature/skills/reader/) | Build full-paper Chinese-English side-by-side, figure/table-aware Markdown readers from a paper's PDF, DOI, or text. |
| [paper:library](./paper/skills/library/) | Keep a local library of papers as parsed markdown with comparable notes and a generated topic index, and find research gaps against it on demand. |
| [paper:summarizer](./paper/skills/summarizer/) | Summarize research papers with precise location references so readers can quickly find core ideas and navigate to relevant parts. |

### Manuscript Pipeline & Data

| Skill | Description |
|---|---|
| [dataset-card](./dataset-card/) | Produce a Datasheets-for-Datasets card with a Hugging Face header whose statistics — scale, label noise ceiling, duplicates, group structure, leakage — are computed from the data files rather than quoted. |
| [nature:data](./nature/skills/data/) | Prepare or audit Nature-ready Data Availability statements, repository plans, dataset citations, and FAIR metadata checklists. |
| [nature:figure](./nature/skills/figure/) | Create, audit, or polish submission-grade Nature-style multi-panel figures in Python (matplotlib/seaborn) or R (ggplot2). |
| [paper:pipeline](./paper/skills/pipeline/) | Build a LaTeX paper from the results hub (numbers, tables, figures, PDF) and check its text against the numbers. |

### Research Projects

| Skill | Description |
|---|---|
| [project:guide](./project/skills/guide/) | Entry point for a research project: sets it up, resumes it, and calls the other skills in order. |
| [project:checker](./project/skills/checker/) | Fact-check an experiment's setup against the code, settings and run stamps. |
| [project:experiments](./project/skills/experiments/) | Register and design experiments: one number and one setup file each. |
| [project:hub](./project/skills/hub/) | Stamp every run and build all numbers, tables and chart values from stamped results. |
| [project:protocol](./project/skills/protocol/) | Smoke test and setup check that must pass before a full run. |
| [research-dashboard](./research-dashboard/) | For older projects that still keep a hand-written dashboard. |

### Planning & Ideation

| Skill | Description |
|---|---|
| [plan:guide](./plan/skills/guide/) | Entry point for thinking a plan through: which interview, map, lens or ideation skill fits the need. |
| [plan:decision-mapping](./plan/skills/decision-mapping/) | Turn a loose idea into a sequenced map of investigation tickets, then drive them to resolution one at a time. |
| [plan:framework-design-alternatives](./plan/skills/framework-design-alternatives/) | Brainstorm alternative architectures for a software framework, library, SDK, or protocol, with trade-offs for each option. |
| [plan:grill-experiment](./plan/skills/grill-experiment/) | Interview that walks an experimental design through fourteen aspects, from prior beliefs to decision rules, until each is settled or open. |
| [plan:grill-me](./plan/skills/grill-me/) | Stress-test a plan or design through a relentless structured interview. |
| [plan:grill-with-docs](./plan/skills/grill-with-docs/) | Stress-test a plan through a relentless interview while producing ADRs and a glossary along the way. |
| [plan:grilling](./plan/skills/grilling/) | Interview the user relentlessly about a plan or design before building starts. |
| [plan:reflect](./plan/skills/reflect/) | Pause mid-task and offer a menu of reflection lenses — pivotal question, failure backtrace, real problem, standard-answer critique, contradicting variables, fact/interpretation/test split, act-as-me. |
| [plan:research-ideation](./plan/skills/research-ideation/) | Develop a research idea into a concrete proposal, paper plan, or experimental design through structured questioning. |

### Presentation

| Skill | Description |
|---|---|
| [darkroom:blog](./darkroom/skills/blog/) | Develop the work into a linked blog series edited in markdown, with minimal figures whose axes are explained in plain language. |
| [darkroom:slides](./darkroom/skills/slides/) | Build a talk as a browser-edited deck that explains with icons, schematics and colour instead of text, exported to PowerPoint at the end. |
| [darkroom:video](./darkroom/skills/video/) | Turn a paper and its codebase into a short narrated explainer MP4 for a post, animating the paper's own figures for a lay audience. |
| [nature:paper2ppt](./nature/skills/paper2ppt/) | Turn a paper, preprint, or reading notes into a Chinese PPTX deck for journal clubs, group meetings, or talks. |

### Visual Explanation

| Skill | Description |
|---|---|
| [visual:guide](./visual/skills/guide/) | Entry point for showing something: page, diagram, chart report, manuscript figure or slides. |
| [visual:answer-me-with-html](./visual/skills/answer-me-with-html/) | Turn an answer into a one-page visual HTML explainer from a short Markdown draft, using the bundled CLI. |
| [visual:excalidraw-diagram](./visual/skills/excalidraw-diagram/) | Create Excalidraw diagram JSON files that argue visually — workflows, architectures, repo layouts — with a Playwright render-and-check loop. Vendored from [coleam00/excalidraw-diagram-skill](https://github.com/coleam00/excalidraw-diagram-skill). |
| [visual:lieflat-charts](./visual/skills/lieflat-charts/) | Template-driven HTML charts and full-page bilingual reports (Lupi, Basics, Glance, Maps, Interactive galleries) with semantic colour presets. |

### Codebase Design & Prototyping

| Skill | Description |
|---|---|
| [code:guide](./code/skills/guide/) | Entry point for codebase design: prototype, architecture review, or repository setup. |
| [code:improve-codebase-architecture](./code/skills/improve-codebase-architecture/) | Scan a codebase for architecture-deepening opportunities, presented as a visual HTML report with guided follow-up. |
| [code:prototype](./code/skills/prototype/) | Build a throwaway prototype — a runnable terminal app for logic questions or multiple toggleable UI variations. |
| [code:setup-matt-pocock-skills](./code/skills/setup-matt-pocock-skills/) | One-time repo setup for the engineering skills: issue tracker, triage labels, and domain doc layout. |

### Notes & Handoff

| Skill | Description |
|---|---|
| [handoff](./handoff/) | Compact the current conversation into a handoff document another agent can pick up. |
| [obsidian-vault](./obsidian-vault/) | Search, create, and organize notes in an Obsidian vault with wikilinks and index notes. |

### Skill Tooling

| Skill | Description |
|---|---|
| [skillkit:guide](./skillkit/skills/guide/) | Entry point for working on skills, with the rules for grouping them in this repository. |
| [skillkit:find-skills](./skillkit/skills/find-skills/) | Discover and install agent skills matching a capability the user is looking for. |
| [skillkit:skill-improver](./skillkit/skills/skill-improver/) | Analyze a session where a skill misfired and iteratively improve that skill's instructions. Use only when explicitly requested. |
| [skillkit:update-skills-readme](./skillkit/skills/update-skills-readme/) | Regenerate the categorized skills catalog in README.md from the current skills in this repo. |
| [skillkit:writing-great-skills](./skillkit/skills/writing-great-skills/) | Reference for writing and editing skills well — the vocabulary and principles that make a skill predictable. |

### Compute & Gateways

| Skill | Description |
|---|---|
| [infra:guide](./infra/skills/guide/) | Entry point for compute and model access: Slurm jobs, free GPUs, and AI gateways. |
| [infra:magpie-switch-back](./infra/skills/magpie-switch-back/) | Move Claude Code from the magpie gateway back to the Claude subscription and recover the sessions it stranded. |
| [infra:slurm](./infra/skills/slurm/) | General strategies for orchestrating HPC work through Slurm: job submission, resource requests, and lifecycle management. |
| [infra:slurm-gpu-probe](./infra/skills/slurm-gpu-probe/) | Probe Slurm GPU availability by type and node — free/used counts, start-time estimates — to plan GPU-heavy jobs. |
| [infra:switchboard](./infra/skills/switchboard/) | Use the EMBL-EBI managed AI gateway: API calls, model choice, keys, budgets, and error troubleshooting. |
<!-- SKILLS-CATALOG:END -->

## Installation

Cloning this repository directly into a tool's skills directory installs
all skills at once. If you only want specific skills, clone anywhere and
copy out the directories you need (each skill is self-contained).

### 1) Codex

> Grouped skills (`<family>/skills/<name>/`) are nested one level deeper than Codex
> and Gemini scan. If they are not picked up, copy or symlink the folders you
> need to the top level: `ln -s nature/skills/writing "$CODEX_HOME/skills/nature-writing"`,
> `ln -s paper/skills/writing "$CODEX_HOME/skills/paper-writing"`.

```bash
git clone https://github.com/lun-ai/skills.git "$CODEX_HOME/skills"
```

> If `$CODEX_HOME/skills` already exists, clone to a temporary location and
> merge instead: `git clone https://github.com/lun-ai/skills.git /tmp/skills && cp -R /tmp/skills/. "$CODEX_HOME/skills/"`.

Usage example:

```text
Use $paper-writing to improve my paper's Introduction.
```

### 2) CC (Claude Code)

Use either a global or project-level installation.

Global:

```bash
git clone https://github.com/lun-ai/skills.git "$HOME/.claude/skills"
```

Project-level:

```bash
mkdir -p .claude
git clone https://github.com/lun-ai/skills.git .claude/skills
```

> If the target directory already exists, clone to a temporary location and
> merge instead: `git clone https://github.com/lun-ai/skills.git /tmp/skills && cp -R /tmp/skills/. "$HOME/.claude/skills/"`.

In prompts, explicitly request a skill by name, for example: `Please use the dataset-card skill`.
Grouped skills take their group prefix: `Please use the nature:polishing skill`.

### 3) Gemini

```bash
git clone https://github.com/lun-ai/skills.git "$HOME/.gemini/skills"
```

> If `$HOME/.gemini/skills` already exists, clone to a temporary location and
> merge instead: `git clone https://github.com/lun-ai/skills.git /tmp/skills && cp -R /tmp/skills/. "$HOME/.gemini/skills/"`.

Then ask concrete tasks in Gemini (for example, rewriting an Abstract with claim-evidence checks).

## License

This project is licensed under the MIT License. See [LICENSE](./LICENSE).

## Acknowledgements

A few of the paper-writing skills started from Prof. Sida Peng's
[notes on doing research](https://pengsida.notion.site/c1a22465a0fa4b15a12985223916048e)
([learning_research](https://github.com/pengsida/learning_research)), first packaged as skills
by Xudong Cai. The repository has since been reorganised and extended well beyond them.
