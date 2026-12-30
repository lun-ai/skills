# Darkroom

The project's plan files, logs and results are the **negatives**. A post, a deck and a video are
all **prints**, developed from them and never invented. Claude develops, checks and prints. The
author's words stay the author's.

Darkroom is a group of three sub-skills. This file says which one to follow and holds the rules
both share. It is not a skill itself: the group has no top-level `SKILL.md`, so each sub-skill is
listed and triggered under its own name.

## Which sub-skill

| The request | Follow | Refer to it as |
|---|---|---|
| A blog post or series, a write-up of what was tried, "rebuild", a `blog.toml` exists | [skills/blog/SKILL.md](skills/blog/SKILL.md) | `darkroom:blog` |
| A deck, a talk, a presentation, a `.pptx` or Google Slides file, a `LINK.txt` exists | [skills/slides/SKILL.md](skills/slides/SKILL.md) | `darkroom:slides` |
| A narrated explainer video (MP4) for a post or a paper, an animation of the paper's figures, a video folder with a `manifest.json` exists | [skills/video/SKILL.md](skills/video/SKILL.md) | `darkroom:video` |

Each sub-skill works on its own and can be named directly, by the user or by another skill. When
both are wanted for one project, do the blog first: the deck then reuses the series' negatives
(`retrospective.md`), its story and its figures instead of gathering them again. A video
accompanies a post: when the post exists, the video follows its order and wording.

Read the shared ground below, then the sub-skill's file in full. A sub-skill reached directly
sends its reader back here for the shared ground.

## Shared ground

These hold for every print, post or slide. The sub-skills add to them and never loosen them.

1. **Developed, never invented.** Every claim, number, reason and reference comes from the
   project's record or from the author. Nothing new is run to fill a gap. An example made up to
   explain an idea is allowed only when the print says in plain words that it is made up.
2. **Every number traces to a source.** In a project with a `hub/` folder that source is the
   results hub (`project:hub`): take the value from `hub/build/numbers.json` by its name, never from an
   older post or a dashboard. Re-derive one headline number from raw outputs before the
   first draft. When the author changes a number or a claim, check it against the source and
   report a mismatch with the numbers.
3. **Reasons are sourced or asked for.** Why a step was taken, what would refute an idea and how
   much the author believes it come from the record or from the author. Never guess a motive.
4. **The author's words stay the author's.** Read the author's current version before changing
   anything. Change only what was asked plus factual fixes, and list every change in the reply.
5. **One message per unit.** One question per post, one idea per figure, one message per slide,
   and the title states it.
6. **Show first, write last.** Before writing words, ask whether a mark, a line, a colour or a
   position already says it. Figures are sparse and readable: follow
   [references/figures.md](references/figures.md) for every data chart, in a post or on a slide.
   **A visualisation, never a table.** Results, comparisons, settings and lists that share a shape
   are drawn, in a post or on a slide: a chart for numbers, a diagram for structure, a ranked list
   on bars for words. A print carries no table. How to replace each kind of table is in
   [references/figures.md](references/figures.md).
7. **Plain words, no internals.** No file paths, script or job names, or internal set names in
   anything published. Settings are described in the reader's words.
8. **Citations are checked, never recalled.** Take the metadata from the project's bibliography,
   the DOI page, arXiv or the publisher. A figure taken from someone else's paper keeps its
   credit on the print.
9. **Private until the author shares.** Prints are published private; sharing is the author's
   choice, made from the page. Flag work under anonymous review and unpublished results produced
   with collaborators before anyone else reads it.
10. **Resume first.** If the print already exists (a `blog.toml`, a `LINK.txt`, a note in
    memory), pick it up from its sub-skill's resume step instead of starting again. Record new
    links and folders in memory so a later session can do the same.

## Layout

```
darkroom/
  README.md                   this file: the router and the shared ground
  references/figures.md       shared: readout rules for every data chart
  skills/blog/                darkroom:blog    SKILL.md, references/, scripts/, assets/
  skills/slides/              darkroom:slides  SKILL.md, references/, scripts/
  skills/video/               darkroom:video   SKILL.md, scripts/, assets/
  .claude-plugin/plugin.json  makes the folder a group, so the sub-skills are darkroom:<name>
```

A rule that more than one sub-skill needs goes in this file or in `references/`, once. A rule only one
needs goes in that sub-skill's folder.

The project these prints come from starts at `project:guide`. Posts for a website or for search ranking
are not prints: that is `media`.

<!--
CHANGE LOG
v14 2026-12-30: numbers come from the results hub where a project has one (project:hub).
v13 2026-12-22: third sub-skill, darkroom:video (skills/video): a narrated explainer MP4 built from
  the paper's figures, at the author's request after the ProClaim LinkedIn video. Its own history
  is in skills/video/SKILL.md. Outstanding there: whether a small table that is itself a paper
  figure may appear in a video, given rule 6.
v12 2026-12-09: shared rule "a visualisation, never a table" (under rule 6), with a replacement
  guide in references/figures.md. The author: "avoid using tables, always use visualisations over
  tables", after finding a table of lens words in the metacognition series not comprehensible.
v11 2026-12-05: split into two referable sub-skills at the author's request. The blog workflow
  (the post, steps 1 to 7, build.py, ideamap.py, history.py, writing.md, publishing.md, the
  template and AUTHOR_GUIDE.md) moved unchanged into skills/blog; skills/slides stays where it
  was. The old top-level SKILL.md is replaced by this README, the router and the shared ground.
  references/figures.md keeps the rules both use (minimal, readouts, cold read, checks); the
  idea map, the work history, the tool table and the post palette moved to
  skills/blog/references/figures.md. Added
  .claude-plugin/plugin.json so the sub-skills are addressable as darkroom:blog and
  darkroom:slides, as the nature group is. There is no bare `darkroom` skill any more: the
  repo's lister reads a folder as one skill or as a group, not both, so both sub-skills carry
  the full trigger descriptions. Earlier history (v2 to v10) is in skills/blog/SKILL.md.
Outstanding: the group has not yet been loaded in a fresh session to confirm the two names
  appear.
-->
