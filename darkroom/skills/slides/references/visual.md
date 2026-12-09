# Showing instead of writing

Read before writing any slide. The patterns here come from six slides the author singled out as
very intuitive in an idea-pitch deck of December 2026: four drawn schematics and two figures taken
from a published paper. They set the default level of information for every deck: **a slide is a
picture with a sentence for a title, a handful of short labels, and at most one plain sentence
beside it.** Everything else is said aloud and written in the speaker notes.

## How much goes on a slide

Measured on the slides the author liked:

| Slide | The picture | Labels in the picture | Words outside it, below the title |
|---|---|---|---|
| Two approaches contrasted | two small schematics side by side | 4, of 1 or 2 words | 31: a caption per panel, one bold question, one scope line |
| One worked example | a sentence split into words over a grid of cells | 13, of 1 or 2 words | 21: one sentence of idea, one line saying it is a sketch |
| A pipeline | pages into a model into a verdict | 5, of 1 to 5 words | 0 |
| Sorting into categories | the same pages, recoloured, and a legend | 6, of 2 or 3 words | 10: one line saying the example is hypothetical |
| A borrowed figure (two slides) | one panel of a paper's figure, large | the figure's own | the source line only |

So the budget for a slide Claude writes is:

- **One picture**, taking at least half of the slide's area.
- **Labels of one to three words**, five at the very most, and only where a shape would otherwise
  be ambiguous.
- **At most 35 words outside the picture and below the title**, and usually far fewer: one
  sentence that says what to take from the picture, and where needed one muted line of scope or
  honesty ("Sketch of the intended use, not model output.").
- **No bullet list beside a picture.** If three things need saying, they are three marks in the
  picture or three slides.

## Decide the picture first

For each slide, before any wording:

1. Write the message as the title: one short sentence.
2. Ask what a listener would have to *see* to believe or understand that sentence. Name the
   objects in it (documents, a model, a database, a sentence, a layer, a verdict) and what
   happens to them (chosen, passed on, sorted, compared, highlighted).
3. Pick the pattern below that fits, and draw the objects as icons and what happens as arrows,
   position and colour.
4. Only then add words: labels where a shape is ambiguous, then one sentence if the picture
   still leaves the takeaway unsaid.
5. Move every sentence that explains, qualifies or gives background to the speaker notes.

If no picture comes to mind, the slide is probably a list (an agenda, a set of questions, a
closing). Those are the exceptions in "Text-only slides" below, and a deck should need few.

## The cues

These are what made the liked slides readable at a glance. Use all of them.

- **One accent, with one meaning.** The deck has a single accent colour and it always marks the
  same thing: the subject of the talk, the part to look at. In the liked deck, highlighter yellow
  meant "what the model relied on" on every slide. Everything else is ink, grey and white.
- **Grey is context.** Whatever is background, unchanged or not chosen is drawn in pale grey, so
  the accent has something to stand out from. Mid grey marks what an outside process chose, when
  that contrast is the point.
- **A small set of icons, reused.** Each object in the talk gets one drawn shape, and that shape
  is the same on every slide: a page is a rounded rectangle of grey lines, a model is a circle
  with its name, a claim or an output is a pill. On its second appearance the audience reads it
  without a label.
- **One running example.** Choose one concrete case and carry it through the deck (one claim, one
  sentence, one prompt). An abstract mechanism becomes a thing that happens to that example.
- **Change one thing between slides.** When a later slide builds on an earlier one, keep the
  picture and change a single feature: recolour the highlights, add one arrow, add the legend.
  The change is the message.
- **Position is meaning.** Left to right is the order things happen. Side by side is a
  comparison, with both sides drawn from the same icons so that only the difference shows.
  Rows and columns are two named dimensions.
- **Highlight inside the title** when one phrase is the term being introduced.
- **Say what is made up.** A schematic, an invented example or a hypothetical category gets a
  short muted line on the slide saying so, and the detail in the notes. This is the shared
  ground's rule on invented examples; it is never dropped to save words.

## Patterns

### 1. Contrast: two small schematics side by side

Use when the message is "these existing approaches share a limitation" or "before and after".

- Two panels built from the same icons in the same layout, differing in one mark (which lines
  are picked, and by what).
- Above each panel, a small pill naming what does the choosing; under each, a caption with a bold
  lead of one or two words and at most eight more words.
- Under both, one bold sentence: the question or the gap the talk takes up.

### 2. Worked example: a real instance laid out on a grid

Use to explain what a method reads, measures or outputs.

- Take one short, concrete instance (a sentence, a row, a prompt) and split it into its parts
  along one axis, each part in its own box.
- The other axis is the method's dimension (layers, steps, conditions), labelled in grey at the
  left.
- Every cell is drawn, most of them blank: a pale cell with a short grey dash. The two or three
  cells that matter are filled with the accent and hold the one word that was read out.
- One sentence under the grid states the idea the example shows.

### 3. Pipeline: icons joined by arrows

Use for "this goes in, this comes out" and for any process with three to five stages.

- Inputs at the left as icons (several pages, not a box labelled "papers"), the acting thing in
  the middle, the result at the right as a filled pill.
- The accent marks the few parts of the input that mattered. A one-swatch legend names it.
- No sentence is needed below it; the title carries the message.

### 4. Sorting: one colour per category, and a legend that gives an example

Use when the message is that things fall into a few types.

- Reuse an earlier picture unchanged and recolour its highlights, one hue per type. This is the
  one slide where the deck uses more than its accent: two more highlighter hues, used nowhere
  else.
- At the right, a legend of at most four entries: a swatch, a bold name of two or three words,
  and under it in grey a quoted fragment of what an instance looks like.
- An arrow from the picture to the legend says "these become those".

### 5. A borrowed figure: one panel, large, with its credit

Use when a published figure already explains the idea better than a redrawing would. The author
liked two panels of a paper's method figure for the same reasons as the drawn slides: a small
schematic with one object per step, arrows left to right, a real example prompt carried through
it, and one colour for the readout.

- One panel per slide, cropped from the original without changes, as large as the slide allows.
- The title may be the name of the thing ("The Jacobian lens") when the figure is someone
  else's explanation and not the talk's own claim.
- A source line at the bottom: figure and panel, authors, title, identifier, year. No other
  text. What the panel shows, step by step, goes in the speaker notes.
- The picture's alt text describes what it shows.
- Record the figure in the README's sources table, as with any source.

When drawing a schematic of your own, draw it in that manner: objects as small shapes, a concrete
example running through, one label per step.

### 6. A data chart

A result is one chart with one panel, re-plotted or cropped to what the title says. The shared
[figures.md](../../../references/figures.md) applies in full: named axes, the cold read. Mark the
series or the bar the title is about with the accent and draw the rest in grey. One sentence
below at most, and no bullets restating the chart.

## Text-only slides

A slide without a picture is allowed for an agenda, a short list of questions, a single
statement, and the closing. It carries at most 3 points of at most 12 words. Give it structure a
picture would have had: a bold short label beside each point, or numbering that later slides
refer back to. Two text-only slides in a row are a sign that one of them wants a picture.

## Drawing it so the author can edit it

The create result of the Slides type is the authority on file format, and on how diagrams are
drawn there; read its diagram instructions before the first picture. Within what it allows, the
liked slides were built as follows, and it kept every word editable in the browser:

- The picture is one container (`<div class="fig">`), positioned on the slide, holding an inline
  `<svg>` for the shapes with an `aria-label` that describes the picture in a sentence or two.
- **Words are not inside the SVG.** Each label is a `<p class="lab">` laid over the drawing at
  its own position, so the author can click and retype it. Every label in a picture carries the
  class `lab`; `preview.py` uses it to tell labels from sentences.
- Shapes are flat: 3 px outlines, rounded corners, no shadows or gradients. Arrowheads are one
  shared SVG marker.
- Colours come from variables in `project/deck.css` (`--ink`, `--mute`, `--line`, `--hl`), so the
  accent can be changed in one place.

A small vocabulary, on a 1920 by 1080 slide:

```html
<!-- a page: an outline and grey lines of uneven length; one line picked out by the accent -->
<rect x="0" y="0" width="290" height="420" rx="12" fill="#FFFFFF" stroke="#C9CED6" stroke-width="3"/>
<rect x="28" y="44" width="234" height="14" rx="3" fill="#DDE1E7"/>
<rect x="28" y="84" width="210" height="14" rx="3" fill="#DDE1E7"/>
<rect x="18" y="113" width="254" height="36" rx="4" fill="#FFE066"/>   <!-- the highlight -->
<rect x="28" y="124" width="234" height="14" rx="3" fill="#1B1F24"/>   <!-- the line it marks -->

<!-- an arrow -->
<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7"
  orient="auto"><path d="M0 0L10 5L0 10z" fill="#1B1F24"/></marker></defs>
<line x1="330" y1="210" x2="460" y2="210" stroke="#1B1F24" stroke-width="4" marker-end="url(#ah)"/>

<!-- a model: a circle; its name is a .lab laid over it -->
<circle cx="570" cy="210" r="96" fill="#FFFFFF" stroke="#1B1F24" stroke-width="3"/>

<!-- a result: a filled pill; its word is a white .lab -->
<rect x="800" y="170" width="260" height="80" rx="40" fill="#1B1F24"/>

<!-- a grid cell: blank, and read out -->
<rect x="0" y="0" width="150" height="68" rx="6" fill="#F3F4F6"/>
<rect x="40" y="28" width="70" height="12" rx="3" fill="#DDE1E7"/>
<rect x="160" y="0" width="150" height="68" rx="6" fill="#FFE066"/>
```

```html
<p class="lab c" style="left:474px; top:191px; font-size:38px; width:192px">model</p>
```

Draw a new icon the same way when the talk has another kind of object (a database as a short
cylinder, a tool as a small box with a notch, a person as a circle over a rounded shoulder
line). Keep it to a few flat shapes, and reuse it.

## Before a slide is done

- No slide shows a table. What a table would have held is drawn as a chart, a diagram or a
  ranked list (the shared figures.md, "A visualisation, never a table"); a slide outline, which is
  a working file, may stay a table.
- Cover the title: does the picture alone say what kind of thing is happening?
- Cover the picture: is the remaining text short enough to be read in the time it takes to say
  the title? If it explains the picture, it belongs in the notes.
- Is the accent on exactly the part the title is about, and nowhere else?
- Does every icon match its earlier appearances?
- Does a made-up example say that it is made up?
