---
name: slides
description: >
  Part of the darkroom group (darkroom:slides). Build or revise a presentation as a web deck the
  author edits in the browser (a Slides artifact on claude.ai). By default every slide explains
  with a picture: icons, schematics, colour and position, with a sentence for a title and very
  little other text. Takes its look and content from an existing PowerPoint or Google Slides
  deck when there is one, and is exported to .pptx or PDF by the author at the end. Use when the
  user wants slides, a talk or a presentation built or revised ("make slides", "a talk from
  this", "use this template", "update the deck", "turn this pptx into something I can edit",
  "make this slide more visual").
---

# Darkroom: slides

A deck is another **print**, and it lives in the browser. Claude builds it as a Slides artifact;
the author opens the link from any machine, edits text and layout in place, and asks Claude for
the rest. PowerPoint is a final export, never the working format.

**Shared ground first.** The rules every darkroom print follows (nothing invented, every number
traced, reasons sourced or asked for, the author's words kept, plain words, private until
shared) are in [../../README.md](../../README.md) under "Shared ground". Read them before the
steps below if they are not already in context. A blog post or series is the sibling sub-skill,
[../blog/SKILL.md](../blog/SKILL.md); when a series exists, the deck reuses its
`retrospective.md`, story and figures.

**The browser deck is the source.** The author changes it without telling you. Read a slide
before you change it, every time. The files on disk are a mirror, stale the moment the author
edits.

`SKILL_DIR` below is this sub-skill's folder.

**Resume first.** If the presentation folder has a `LINK.txt`, the deck exists: read its README,
then go to step 4.

## The slide

**A slide shows; the speaker tells.** By default every slide Claude writes explains its message
with a picture (icons, a schematic, a chart, colour and position) and keeps words to what a
picture cannot carry. The level to aim for, the cues and the patterns are in
[references/visual.md](references/visual.md). Read it now, in full, before writing any slide.

- **One message per slide**, stated by the title as a short sentence ("Accuracy falls after
  step 20"), not a topic label ("Results").
- **One picture per slide, decided before the words.** A drawn schematic, one chart with one
  panel, or one panel of a published figure with its credit. It takes at least half the slide.
- **Labels of one to three words** inside the picture, five at most.
- **At most 35 words outside the picture and below the title**: usually one sentence that says
  what to take from the picture, and a muted line when the picture is a sketch or the example is
  made up. No bullet list beside a picture.
- **One accent colour with one meaning** through the whole deck, grey for context, and the same
  icon for the same object on every slide.
- **A data chart** is re-plotted or cropped to the panel the title is about. Few marks, readable
  axes, no figure title (the slide title is the title).
  [../../references/figures.md](../../references/figures.md) applies.
- **A text-only slide is the exception**: an agenda, a short list of questions, a single
  statement, the closing. It carries at most 3 points of at most 12 words.
- Explanation, caveats and what to say go in the **speaker notes**, written as what the speaker
  would say; backup material goes after the closing slide.

When a slide you write breaks a limit, turn words into marks, cut it or split it; never shrink
the type to fit. A slide the author designed, or brought from an existing deck, is theirs: carry
it over as it is and mention the limit it breaks rather than rewriting it. When the author asks
for more text on a slide, or for a text slide, that is their call and it stands.

## The presentation folder

Talks live together in one slides repository, one folder per presentation. That repository holds
presentation artefacts only. The project's code, data, papers and figures stay in their own
repositories and are read from there.

```
<slides repo>/<presentation>/
  README.md           the talk, the deck's link, and where every source lives
  LINK.txt            the deck's link
  project/            mirror of the deck: deck.json, deck.css, slides/<id>.html
  preview/            picture sheets from preview.py, stale after any edit
  img/                every picture uploaded to the deck, and blob-ids.txt mapping
                      each uploaded id to its file name (preview.py needs it)
  <original>.pptx     the author's own deck or template, never modified
```

**Write only inside the presentation folder.** Never create, change or delete a file in a source
repository, in another presentation's folder, or at the slides repository's top level. A source
is read where it lives and is not copied in; only what the deck shows (a picture, cropped or
converted for a slide) is saved, under `img/`.

**README.md is the map to the sources.** Keep it current in the same turn as any change that
adds or drops a source:

```markdown
# <Talk title> · <venue> · <date>

Deck: <link>

## Sources (read-only, in their own repositories)

| What | Where it lives | Used for |
|---|---|---|
| Paper, submitted version | <absolute path or repo URL>, <commit or date> | slides 4 to 14 |
| Figure 3 | <path>, made by <script> | "Context" slide |

## Files here

<one line per file or folder in this presentation folder>
```

Each row gives enough to find the source again: a path or URL, and a commit, version or date
when the source changes over time.

The Artifact tool publishes only from under the working directory or the scratchpad. When the
session's working directory is the slides repository, publish straight from the presentation
folder. Otherwise write and publish from a scratch folder, then copy `project/` into the
presentation folder after every publish.

## 1. Gather

Find what the talk is made from: an existing deck or template, a darkroom series
(`retrospective.md`, posts, figures), a paper, the project's results. A Google Slides deck is
downloaded by the author as .pptx (File → Download) and put in the presentation folder. Write the
README's sources table now, before building.

Read an existing deck with

```
uv run --no-project --with python-pptx==1.0.2 --with pillow \
    python "$SKILL_DIR/scripts/read_pptx.py" <deck.pptx> <scratch folder>
```

It reports the look (fonts, theme colours, title and body sizes, backgrounds) and each slide's
shapes in pixels on the deck's 1920-wide canvas, and saves every picture already cropped as the
slide shows it. It never writes to the .pptx.

Then write the outline as a table, one row per slide: the title sentence, **the picture** (which
pattern from references/visual.md and what it draws), and where its content comes from. Choose
the deck's running example and its one accent here. A row whose picture column is empty is a
text-only slide and needs a reason. Show the outline to the author before building when the
talk is new; when adopting an existing deck the original is the outline.

Done when every source has a row in the README with where it lives, an existing deck's dump and
pictures are on disk, a new talk has an outline with a picture named for each slide, and nothing
outside the presentation folder was written.

## 2. Create the deck

Call the Artifact tool's `quickstart` with intent `slides`, then create the deck from the Slides
type it names. **The create result carries the type's own instructions for the file format and
the calls. They are the authority on format; follow them over anything remembered from an
earlier deck.**

- **The look comes from the existing deck when there is one**: its background, fonts, colours
  and sizes go into `project/deck.css`. This overrides the type's default palette and typeface
  advice. With no existing deck, design one plain look: light background, one typeface, one
  accent that keeps one meaning. Put the colours in variables in `project/deck.css`.
- **Draw the pictures as references/visual.md describes**: shapes in an inline SVG, every word a
  `class="lab"` text element laid over it, so the author can retype any label in the browser.
  Reuse an icon's markup exactly wherever its object appears again.
- **Adopting a deck**: rebuild each slide from the dump at the same positions and sizes (1 pt is
  2 px), in the dump's order, so later shapes paint over earlier ones. Keep the author's wording
  exactly. A hidden slide stays hidden. Speaker notes go in each slide's notes.
- **Upload the pictures** from `img/` and record each returned id in `img/blob-ids.txt`.
- Where the original has an empty box the author will fill, leave a bracketed grey placeholder
  such as `[Content to add]`, so there is something to click in the browser. List every
  placeholder you added in your reply.

Write `LINK.txt`, put the link in the README, and give the author the link as soon as the cover
is up. The deck is private; sharing it is the author's choice, made from the page.

Done when every slide of the outline or the original is published, the link is in `LINK.txt`
and the README, and `project/` is mirrored in the presentation folder.

## 3. Look

```
uv run --no-project --with pillow \
    python "$SKILL_DIR/scripts/preview.py" <presentation folder> <scratch folder>
```

It draws each slide with a local headless Chromium, four to a sheet, and prints for each slide
whether it has a picture, its labels, and the words outside the picture against the limits. It
marks a slide `OVER` when it breaks one, `TEXT-ONLY` when it has no picture, and `EMPTY` when it
holds only a title or a placeholder. Read the sheets:
a title wrapping into a figure, text overflowing or hidden behind a picture, a figure too small
to read, pictures stacked in the wrong order. Then put each slide through the questions that
close references/visual.md: with the title covered, does the picture say what is happening, and
is the accent only on what the title is about? Fix what is clearly wrong in one pass and say
what you changed.

The preview is an approximation: the machine may lack the deck's fonts, so line breaks differ.
If no Chromium is found, say plainly that the deck was not looked at.

Done when every slide was looked at or the author was told it was not, each slide marked OVER is
either yours and fixed, or the author's and reported, and each TEXT-ONLY slide of yours is one
of the allowed exceptions.

## 4. Edit loop

The author edits in the browser and asks for changes in chat or in a comment on the deck.

1. Read the deck's index and each slide you will touch, then change only those.
2. A publish refused because the author saved meanwhile: read their version, reapply your change
   onto it, publish again. Never resend your earlier copy.
3. A slide the author is working on right now (it changed during this turn) is left alone: tell
   them what you would have changed.
4. After each publish, mirror `project/` into the presentation folder, update the README if a
   source was added or dropped, and list what you changed.

New content for a slide still follows **The slide**: asked to add a point, look first for the
mark, label or colour that makes it, and add a sentence only when none does. Every number traces
to a source, as the shared ground requires.

Done when the author's edits are intact, every change you made is listed in your reply, and the
mirror matches what you last published.

## 5. Export

The author exports from the page (Share › Export) to .pptx or PDF when the talk is final; Claude
cannot do this step. Before they do, run step 3 once more and remind them that fonts the other
machine lacks will be substituted in PowerPoint, and that a hidden slide and any bracketed
placeholder left in the deck go into the export as they are.

<!--
CHANGE LOG
v6 2026-12-05: visual-first default, at the author's request. The author found slides 2, 3, 4,
  5, 7 and 10 of an idea-pitch deck very intuitive (a side-by-side contrast, a worked example on
  a grid, two panels of a paper's figure, a pipeline of icons, and colour-coded categories) and
  asked that the skill keep that level of information by default and explain with icons and
  visual cues instead of extensive text. "The slide" now puts one picture first and caps the
  words outside it at 35 (it was 3 points of 12 words, 40 words in all, which now applies only to
  text-only slides); new references/visual.md holds the budget, the cues, six patterns and the
  drawing conventions; step 1 ends on an outline that names each slide's picture; preview.py
  counts labels apart from sentences and marks text-only slides. Also: now addressable as
  darkroom:slides, with the shared rules in ../../README.md.
v5 2026-11-19: dropped the tell-before-upload step at the author's request: a deck is private
  by default, so no warning is needed.
v4 2026-11-19: one slides repository of presentation folders; README.md maps the sources, which
  stay in their own repositories; writes are confined to the presentation folder.
v3 2026-11-19: rewritten around the Slides artifact: the deck is edited in the browser and
  exported to .pptx at the end. Removed the markdown -> .pptx build (slides.py, style.toml, keep
  mode, pull) and the Google Slides reference. New read_pptx.py and preview.py. The author
  preferred this after trying both on one talk.
v2 2026-11-18: kept slides and pull --adopt.
v1 2026-11-18: first version, markdown source built into a template's placeholders.
Outstanding: the exported .pptx has not been inspected; preview.py cannot draw the Slides type's
  own connector and icon elements (inline SVG draws) and uses whatever fonts the machine has. The
  visual-first rules have not yet been used to build a new deck from scratch.
-->
