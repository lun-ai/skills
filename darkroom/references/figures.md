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

This applies to every chart however it is made: chart block, `visual:lieflat-charts`, matplotlib, or a
figure copied from the project.

- **Each axis has a plain-language title** saying what is measured and in what unit, written for
  someone who has not read the methods. An axis of categories may skip its title only when the
  labels already say what they are.
- **A score's axis says what its ends mean**: which end is high or good, and what the anchor values
  stand for. `0 / 0.5 / 1` alone tells the reader nothing.
- **No undefined shorthand on the figure.** A metric name, a code or an abbreviation gets replaced
  by what it measures. Keep the term in brackets only if the print uses it.
- **Everything that encodes something is named on the figure**:
  reference lines (say what the line is), bands (say what they span), dashes, panels, colours.
  Legend entries stand alone: `thinking off`, not `off`.
- **Then keep it sparse.** Axis titles are the words a chart earns: they may run to about ten words,
  and they are what lets the caption shrink.

✓ y: `Drift from the profit goal (0 = kept to it, 1 = left it)` · x: `Quarter of the simulated run`
✗ y: no title, ticks `0 / 0.5 / 1` · x: `quarter` · a caption that has to define the score

✓ y: `Probe accuracy on held-out steps (0.5 = chance, 1 = perfect)`
✗ y: `AUROC`

**The caption is light**: one short sentence in plain words of your own, saying what to see. No result
numbers, ranges or extra findings: the values are on the marks. If something needs defining, put it on
the axis or the legend.

**The cold read.** View the rendered figure and cover the caption and the prose (on a slide: the
title and the speaker notes). Pick one mark and say in a full sentence what it means ("in quarter
20, Gemma without thinking had drifted about 0.8 from the profit goal, where 1 means..."). If you
cannot, or you need a word that only the methods explain, fix the figure.

## A visualisation, never a table

The author does not want tables in a print: a table makes the reader do the comparing. Anything
that would have been a table is drawn, so the comparison is visible before a number is read.

| What the table would have held | Draw it as |
|---|---|
| Numbers for a few groups and conditions | grouped bars, with the value printed on each bar |
| Differences that can be positive or negative | bars from a zero line, the line labelled |
| Two conditions per item | a dumbbell or a slope chart |
| Many rows by many columns of numbers | a heat map, the scale named |
| A ranking of words or items with scores | a ranked list, each entry on a bar whose length is its score |
| Counts of outcomes per group | stacked or grouped bars out of the group's total |
| Settings, arms or definitions that are not numbers | a diagram: one box per item, the differing part in colour; or a short paragraph |
| A sequence of steps or a mapping from one thing to another | a flow or a two-column diagram with lines between the pairs |

(This file is working guidance, not a print, so the table above stays.) The exact numbers a table
would have listed go on the marks themselves, as value labels, so nothing is lost. Two or three
numbers need neither a table nor a figure: put them in the sentence. Working files that are never
published, such as a retrospective or a slide outline, may keep their tables.

## Checks before a figure goes in

- One idea per figure. Split a figure making two points.
- No title or source line inside the figure. Axis titles stay.
- A data chart passes the readout rules and the cold read above.
- One palette per print, and a colour means the same thing everywhere in it.
- The numbers in a figure match the text and every other figure. A figure is a number too.
- No table is left in the print: each one has been drawn, following the section above.
- Alt text and caption say what the reader should see, not what the chart type is, in one short, plain
  sentence.
- A figure that shows an example or a sketch, not a result, says so next to it.
