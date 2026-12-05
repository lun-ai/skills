# Figures: minimal, with clear readouts

Shared by both sub-skills. It covers what every figure owes its reader, in a post or on a slide.
What is particular to posts (the idea map, the work history, the tool table, the post palette)
is in [../skills/blog/references/figures.md](../skills/blog/references/figures.md). What is
particular to slides (drawn schematics, icons, colour as a cue) is in
[../skills/slides/references/visual.md](../skills/slides/references/visual.md).

**Simple and minimal, always.** The author wants every figure sparse: the fewest marks that show
the point, short words, flat shapes, one palette, and nothing that is only decoration. A mark
that carries no meaning is cut. When unsure, cut a node or a word.

**The rule:** cut marks and decoration, never the words needed to read a value. No chart titles,
subtitles or source lines inside the figure, and labels of one to four words, but every data
chart names what it measures, so a reader can make their own observation before reading the
caption. The figure says how to read it; the caption, or the slide's title, says what to see.

## Readouts (every data chart)

This applies to every chart however it is made: chart block, lieflat-charts, matplotlib, or a
figure copied from the project.

- **Each axis has a plain-language title** saying what is measured and in what unit, written for
  someone who has not read the methods. An axis of categories may skip its title only when the
  labels already say what they are.
- **A score's axis says what its ends mean**: which end is high or good, and what the anchor values
  stand for. `0 / 0.5 / 1` alone tells the reader nothing.
- **No undefined shorthand on the figure.** A metric name, a code or an abbreviation gets replaced
  by what it measures. Keep the term in brackets only if the print uses it.
- **Everything that encodes something is named on the figure or in the caption's first clause**:
  reference lines (say what the line is), bands (say what they span), dashes, panels, colours.
  Legend entries stand alone: `thinking off`, not `off`.
- **Then keep it sparse.** Axis titles are the words a chart earns: they may run to about ten words,
  and they are what lets the caption shrink.

✓ y: `Drift from the profit goal (0 = kept to it, 1 = left it)` · x: `Quarter of the simulated run`
✗ y: no title, ticks `0 / 0.5 / 1` · x: `quarter` · a caption that has to define the score

✓ y: `Probe accuracy on held-out steps (0.5 = chance, 1 = perfect)`
✗ y: `AUROC`

**The caption** has at most one clause on how to read anything the figure could not label, then what
to see. If it is mostly definitions, move them onto the axes.

**The cold read.** View the rendered figure and cover the caption and the prose (on a slide: the
title and the speaker notes). Pick one mark and say in a full sentence what it means ("in quarter
20, Gemma without thinking had drifted about 0.8 from the profit goal, where 1 means..."). If you
cannot, or you need a word that only the methods explain, fix the figure.

## Checks before a figure goes in

- One idea per figure. Split a figure making two points.
- No title or source line inside the figure. Axis titles stay.
- A data chart passes the readout rules and the cold read above.
- One palette per print, and a colour means the same thing everywhere in it.
- The numbers in a figure match the text and the tables. A figure is a number too.
- Alt text and caption say what the reader should see, not what the chart type is.
- A figure that shows an example or a sketch, not a result, says so next to it.
