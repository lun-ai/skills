# Editing this blog

You edit the markdown files (`part1.md`, `part2.md`, …). The pages in `site/` are rebuilt from
them; never edit those by hand. When you are done, ask Claude to "rebuild". Your edits are
committed on their own first, any number you changed is checked against its source, and the
posts are republished to the same links.

## What gets published

- The `#` heading is the post title.
- The header block at the top (`part`, `status`, `date`, `experiments`) is not shown. `status: unfinished` adds an
- `experiments: E004, E005` in the header lists the experiment numbers this part reports (`none` if it
  reports no run). They are printed beside the part number in the meta line and in the series list at
  the bottom of every post, so a reader can tell which part covers which experiment.
  amber work-in-progress label and, for you alone, a box under it on the published page: "I have
  reviewed this post: mark it finished". Tick it when you have read the post and are happy with it,
  or tell Claude the post is approved; either way Claude sets `status: finished` the next time it
  works on the series, the label turns green and the box goes away. If the post changes after your
  tick, the box clears and asks you to tick again. In your own view the tick shows at once on
  that page and on the series cards of every other post; readers see it after Claude's next
  rebuild; `date` sets the date in the line above the title.
- Everything between the title and the first `##` heading is working notes: not published.
- `## Important notes …` and `## Open points …` sections are not published. Put requests for the
  next build there.
- Anything inside `<!-- … -->` is not published. Use it for notes to yourself, or to hide a
  paragraph or table without deleting it.
- Every `##` heading appears in the "In this post" list; `###` headings join it when a post has
  fewer than three `##` sections.
- LaTeX-style quotes ``` ``like this'' ``` become curly quotes.

## Where to find things in a section

Each numbered section that reports a run keeps its facts in up to four paragraphs, always in
this order and always opening on the same bold word:

```
**Question.** What this section sets out to find, as one plain question.

**Dataset.** What the data was: source, size, split.

**Model.** Which model, and what was set on it. (**Model and training.** when something was trained.)

**Evaluation.** How it was scored: what is compared, the measure and what its values mean. No results.
```

Why the step was taken is the ordinary text before those four. After them come only an example and
the figures: results go in the closing, and the build flags any other text there. Every such section has a Question; another label is missing only when the section
has nothing for it. If a Question does not say what you were asking, rewrite it: it is yours.
To comment on a fact, search the file for its label. Keep the labels as they are when you edit,
so the next search still finds them.

After the last numbered section comes the closing, `## What the results say, in plain words`, the
only place in the post that describes results: each question, in bold, with its answer in two or
three plain sentences. Read it to check that the post answered what it asked.

## Result numbers

In the closing, each question holds at most three result numbers, each written as a macro:
`{{result: 87.2% | where it comes from}}`. The page shows only `87.2%`. In a series
that reads a results hub it is a name instead, `{{result: AccuracyHint}}`, and charts use
`{{series: Accuracy}}`: the values update by themselves, so change them in the hub, not here. A setup number that looks
like a result is written `{{setting: 50%}}` and is not counted. If you type a number there without
a macro, the build points it out and Claude adds the macro and its source. Captions
hold no result numbers.

## Charts: data lives in the markdown

Write a fenced block tagged `chart`. Charts carry no titles, but each axis says in plain words what
it measures, and a score's axis says what its ends mean. Say what the reader should see in the
`caption`, in one short, plain sentence with no result numbers. The build reports `CHECK` on a chart missing `ylabel`, a lines chart missing `xlabel`, or
a `ref` with no label.

````
```chart
type: bars
ylabel: Share of claims judged correctly (1 = all of them)
xlabel: Type of claim
groups: SUPPORT, REFUTE, all
series: agent alone = 0.80, 0.73, 0.75
series: with objections = 0.87, 0.27, 0.62
y: 0, 1
caption: Objections helped true claims a little and broke false ones.
```
````

| Key | Used by | Meaning |
|---|---|---|
| `type` | all | `bars` or `lines` |
| `series: name = v1, v2, …` | bars, lines | one per series; a legend appears only for two or more |
| `groups: a, b, c` | bars | category labels under the bars |
| `x: a, b, c` | lines | labels along the bottom |
| `panel: name` | lines | starts a small multiple; the `series` lines after it belong to it |
| `y: low, high` | bars, lines | value range; automatic if left out |
| `ref: value label` | bars, lines | dashed reference line, with a label saying what it is |
| `values: off` | bars | hide the numbers above bars |
| `ylabel: text` | bars, lines | required: what the values measure, in plain words, with the meaning of a score's ends; shown above the plot |
| `xlabel: text` | bars, lines | what runs along the bottom; required for lines, and for bars unless the group labels already say it |
| `caption: text` | all | the sentence under the chart |

## No tables

Posts carry no tables: a result is shown as a chart, a diagram or a ranked list, with the values
printed on the marks. The build flags a table it finds. Two or three numbers go in the sentence.

## Figures

- `![caption](fig/name.png)` on its own line becomes a framed figure with that caption.
- `<!-- svg: fig/name.svg | caption -->` inlines an SVG file, for charts made with another tool.
- Keep text inside figures to a minimum: no titles, short labels, but keep the axis titles. The
  figure says how to read it; the caption says what to see.
- Captions are light: one short, plain sentence, at most 30 words, no result numbers. The build flags
  a heavier one. The words about the result go in the closing.
- Each post opens on an idea map (`fig/<name>.png`): a graph of the series' ideas up to that post,
  with what held up, what was refuted or revised, where the work looped back, and under it the
  post's question, what would refute it and your credence. To change it, edit `fig/<name>.toml`
  (each node has a name, its experiment number `exp`, a `status`, a `lane` and the ids it comes
  `after`) and ask for a rebuild,
  or nudge `fig/<name>.excalidraw` on excalidraw.com and export the PNG over the old one. The
  refuting conditions and the credence are yours: correct them whenever they are not what you
  believe.
- Each post closes on a work history (`fig/<name>-history.png`) under `## How the work unfolded`:
  one box per task with why it was done and what it found, and on each arrow why that finding led
  to the next task. To change it, edit the `why`, `found` and `so` lines in
  `fig/<name>-history.toml` and ask for a rebuild. The `why` and `so` lines are your reasons:
  correct any that are not why you did it.
