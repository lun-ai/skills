---
name: blog
description: >
  Part of the darkroom group (darkroom:blog). Develop a technical project's notes, plans and
  results into a blog post or a series of linked posts that the author keeps editing in
  markdown, each opening on an idea map and closing on a work history. Use when the user wants
  to turn research or engineering work into a blog, write up what they tried, says "rebuild" on
  an existing darkroom series, or approves a post, in words or with the review tick on the page.
---

# Darkroom: blog

A post is a **print** developed from the project's negatives. The author edits the markdown by
hand: **dodge and burn**. Claude develops, checks and prints.

**Shared ground first.** The rules every darkroom print follows (nothing invented, every number
traced, reasons sourced or asked for, the author's words kept, plain words, private until
shared) are in [../../README.md](../../README.md) under "Shared ground". Read them before the
steps below if they are not already in context. A deck or a talk is the sibling sub-skill,
[../slides/SKILL.md](../slides/SKILL.md).

`SKILL_DIR` below is this sub-skill's folder (`darkroom/skills/blog`). Build with:

```
uv run --no-project --with markdown==3.7 python "$SKILL_DIR/scripts/build.py" <series>/blog.toml
```

**Resume first.** If a `blog.toml` for this work exists (check memory and the project), skip to
step 6.

## The post

Every print has the same plain shape, in the manner of a research post on anthropic.com: a light
page, a meta line, a question for a title, and prose carrying the results.

- Title: the question the post answers. Above it, the meta line ("Research diary · Part 2 of 3 ·
  date"); below it, the series name when it differs from the title.
- An undated opening section that picks up where the previous post stopped, says why the question
  matters and ends on the post's **idea map** (see step 4), then numbered sections in the order
  the work happened, **each with its dates in the heading**:
  `## 4. Steering the model's internal state (6–12 Sep 2026)`.
- **Each numbered section has a labelled core**, so the author can go straight to a fact and
  comment on it: up to four paragraphs, in this order, each opening on its label in bold,
  `**Question.**`, `**Dataset.**`, `**Model.**` (`**Model and training.**` when something was
  trained) and `**Evaluation.**`. The Question says in one plain sentence what the section sets
  out to find, so the three after it have something to be read against; it is never dropped,
  and the first paragraph after the core opens on its answer. One point per paragraph, the
  paragraphs together, one of the other three labels dropped only when the section has nothing
  for it. The explanation goes in ordinary paragraphs before or after the core, never between
  its paragraphs. The full rule is in
  [references/writing.md](references/writing.md), "Section layout".
- **A section shows its setup before it asks.** Directly above `**Question.**` sits the section's
  **setup figure**: the decisions the setup made, one numbered panel per decision, each zooming
  into the one before: which items are compared and what put them in their groups, what differs
  between the conditions, when in a run the measurement is taken, and where exactly. One
  sentence above it says how to read it. It holds what went in, never what came out, and the
  three paragraphs after the Question still state the same facts in words. A section whose setup
  is an earlier section's points back to that section and draws nothing; a setup with no
  decision to draw needs no figure. See step 4 and
  [references/figures.md](references/figures.md), "The setup figure".
- Paragraphs, not bullets, and **no tables**. Each step's key result sits in **one** figure: a
  chart, a diagram or a ranked list, with axes a newcomer can read, the values printed on the
  marks, and a caption that says what to see. Anything that would have been a table is drawn
  (the shared figures.md says how); two or three numbers go in the sentence. The text
  explaining a result comes before its figure. Many sections need no result figure.
- Unfinished work: `status: unfinished`, and a short closing teaser rather than a result. The page
  shows an amber `unfinished` label and, to the author alone, a **review tick**: a box under the
  label that reads "I have reviewed this post: mark it finished". Once the author approves the
  post, by ticking the box or in words, it is `status: finished`, the label is green and the box
  is gone (see "When the author approves a post" under step 6).
- A closing section, `## How the work unfolded`, that holds the post's **work history** (see
  step 4) under one short paragraph saying how to read it. It comes after the last numbered
  section and before any teaser and the references. Every post has one.
- A `## References` list, the series cards, and one link to the public repo in the footer.
- **Each part is labelled with its experiment numbers**, not with "Part 3" alone. The header line
  `experiments: E004, E005` lists the experiments the post reports (`none` when it reports no run),
  and the build prints them beside the part number in the meta line and on every series card:
  `Part 3 · E004`. They are the same numbers as on the post's idea map and work history, so the
  cards, the map and the sections point at one another. Take them from the project's record, never
  invent one, and when a post gains or loses an experiment, republish every post, because each one
  shows every card. The build flags a post whose header has no `experiments` line.

The post carries no dated timeline chart, no boxed findings, no "what went wrong" lists, and no
internal paths. Those belong in the working notes. The one internal id it keeps is the experiment
number (`E004`), on the idea map and where a section reports that experiment, and beside the part
number in the meta line and the series cards.

## 1. Gather the negatives

Find everything the project tried: dashboards, plan files, result folders, commits, deleted plans.
For a large project, send a read-only subagent to sweep for pieces you have not read. Write
`retrospective.md` in the series folder. It is a **working file, never published**: pieces in date
order, each with its setup, results and plain-words problems, why it was done and what its
finding prompted next, so the author can recall the work.
Re-derive one headline number from raw outputs.

Done when every piece of work has a date, a setup, a result, a reason and a note of what it led
to (or a mark that the record does not say); one number has been re-derived;
and nothing new was run.

## 2. Choose the story

Use the grilling skill. One question at a time, each with a recommendation: audience, where it
opens, which pieces go in, how to cite flawed or superseded results, what to do with unfinished
work. If the author states their own narrative, take it. Split into one post per question the work
asked.

Then settle the idea map. Lay the work out as a graph, the way a commit graph lays out a codebase:
each idea or experiment is a node, and for each one record its experiment number where the
project has one, what it followed from, whether it held
up, was refuted, was revised into another idea or is still open, and whether its result sent the
work back to an earlier idea. For each post add what result would refute its idea and the author's
credence, before and after. Take these from the record where it states them. Ask the author for
the rest: a refuting condition or a credence is never guessed.

Done when the decisions are recorded as a table in `retrospective.md`, each post has a question
as its title and an assigned list of sections, and the graph of ideas and each post's refuting
conditions and credence are recorded.

## 3. Develop the drafts

Run `build.py init <series> --series "Series name" --parts N`. Write each post in the shape above,
following [references/writing.md](references/writing.md). Read it now, in full.

Done when every numbered section that reports a run has its labelled core (a Question, then
Dataset, Model and Evaluation as far as each applies) with the explanation outside it and the
question answered in the first sentence after it, each such section is marked as needing a
setup figure or names the earlier section whose setup it shares, every number in the drafts
traces to a source, no file path or internal name remains in
published text, every reference was checked against a real source, and each place where only the
author knows the reasoning has a `<!-- YOUR THINKING -->` prompt.

## 4. Make the figures

Follow the shared [../../references/figures.md](../../references/figures.md) and then this
sub-skill's [references/figures.md](references/figures.md). Every figure is simple and minimal: few
marks, few words, the series palette, nothing decorative. Minimal never costs the readout: every
data chart names its axes in plain language, so a reader can make their own observations from it.

First, one **idea map** per post, drawn with `scripts/ideamap.py`. It exists for continuity: a
reader arriving from the previous post sees where this one picks up, without loading a new
context. It is a graph, like a commit graph: the series' ideas as nodes on lanes, one band per
post, with branches, dead ends, revisions and loops drawn as such, and the current post's nodes
marked. Like a paper's abstract it is an easy way in with very little text: marks and lines carry
everything they can, and full sentences are kept for the current post's question and what would
refute it. A meter shows the credence.

Second, one **work history** per post, drawn with `scripts/history.py`, in the post's closing
section. The idea map opens the post on the series; the work history closes it on the actions
taken in this post. It is one connected diagram that says, for each task, why it was done, what
it found, and why that finding prompted the follow-up work.

Third, a **setup figure** for each numbered section whose setup is its own, drawn with
`scripts/setupfig.py` and placed directly above the section's `**Question.**`. A setup is a
list of decisions, and the figure draws them so the reader has a picture of what is compared
before reading what was asked: a `flow` panel for which items are compared (from everything
that was run down to the groups, every count shown and every dropped item accounted for), a
`grid` for what differs between the conditions, a `timeline` for when in a run the measurement
is taken, and a `strip` for where exactly. Use only the panels the section has a decision for,
widest first. Every count and choice in it comes from the record and agrees with the section's
Dataset, Model and Evaluation paragraphs.

Then the result figures: built-in chart blocks first, then lieflat-charts, excalidraw-diagram or
answer-me-with-html.

Done when each post opens on an idea map whose shape shows how the post follows from the earlier
ones, with no sentence a mark could replace, whose question the sections answer and whose
refuting conditions and credence came from the record or the author, each post closes on a work
history whose tasks match its sections and whose reasons came from the record or the author,
each section with a setup of its own has a setup figure above its Question that shows every
decision of that setup with counts that add up, holds no result, and passes its own cold read
(from the figure alone: what is compared with what, how many of each, and when and where it is
measured),
each figure makes
one point, carries no title or source text, has a caption saying what to see, and matches the
numbers in the text, each data chart passes the cold read in the shared figures.md, and the text explaining each result
figure sits above it.

## 5. Print

Build. Every post must report `ok`. Publish and link the posts as
[references/publishing.md](references/publishing.md) describes, and record the links in
`blog.toml` and in memory. Switch on the review tick of every post that is not finished
(publishing.md, "The review tick"), and tell the author it is there: they review on the page and
tick the box, with no message to write.

Done when every post is published, the series cards link to each other, every unfinished post's
page answers a read of its review tick, and the author has every link.

## 6. Dodge and burn

**Read the review ticks first**, every time you come back to a series: on "rebuild", on "check
the reviews", and before any build or republish. Run `build.py review <series>/blog.toml` for
each post's status and build id, then read the tick of every post that is not finished, as
[references/publishing.md](references/publishing.md), "The review tick", describes. A tick whose
build id matches is the author's approval: run "When the author approves a post" below for that
post before anything else, because a rebuild after an edit changes the build id and the tick
would no longer name what is on the page. Say in your reply which posts were ticked.

The author edits the markdown and says "rebuild". Run the edit loop in
[references/publishing.md](references/publishing.md): commit the author's edits on their own,
check what they changed, apply only what was asked plus factual fixes, rebuild, republish, commit.

A post whose numbered sections lack the labelled core (writing.md, "Section layout") gets it on
the next rebuild: move each sentence about the data, the model or the scoring under its label,
keep the author's wording, and leave the explanation where it reads best, before or after. It is
a regrouping, not a rewrite: no sentence is added, dropped or reworded beyond the joins, and the
reply lists each section that was regrouped. A label with nothing in the section's text to fill
it is left out and named in the reply, never filled from memory.

A section that has the other labels and no `**Question.**` gets one on the next rebuild. This
is the one label that may need a new sentence. Take it from the section's own lead-in where
that already says what was being asked, moving the sentence under the label, or from the
question the project's record registers for that experiment. Where neither says it, leave the
`<!-- YOUR THINKING -->` prompt writing.md gives; never write a question back from the result.
Then check that the first paragraph after the core opens on the answer, and move the answering
sentence up when it sits lower. The reply lists, for each section, the question and where its
wording came from, so the author can correct any that is not what they were asking.

A section of an unfinished post that reports a run with a setup of its own and has no setup
figure gets one on the next rebuild, above its `**Question.**`. It is drawn from the section's
own Dataset, Model and Evaluation paragraphs and the record, and adds no fact: a count the
record does not give is asked for, never estimated. The reply lists each section that gained a
figure and each one left without, with the reason (it shares an earlier section's setup, or its
setup has no decision to draw). A finished post gets setup figures only when the author asks.
When the author asks for a plot "to explain the setup" of a section, this is the figure they
mean.

A post that still holds a table gets a figure in its place on the next rebuild, as the shared
figures.md describes; the build flags each table it finds. A post that still opens on a radial question map (a centre question with one-word branches) gets
an idea map in its place on the next rebuild, as step 4 describes. A post with no work history
gets one, and one that sits anywhere but the closing section moves there. When a post's result changes,
its node's status in every later post's map and the credence are checked too.

Done when the author's commit and yours are separate, every changed number was checked, and every
change you made is listed in your reply.

**When the author approves a post.** Approval is the trigger, and it needs no further question.
It comes in two forms, and each is enough on its own. The author says a post is approved,
reviewed, finished or good to go ("part 3 is approved", "parts 1-4 are reviewed and finished",
"looks good, done"). Or the author ticks the review box on the post's page, and the tick names
the build that the current source gives. Only the page's owner can tick it, so a tick is the
author's act; never write the tick's record yourself. Then, in the same turn:

1. Set `status: finished` in the header of each approved post, and only those. Never set it on
   your own judgment, and never on a post the author has not named or plainly included.
2. Rebuild. The post's label and its series card turn from amber `unfinished` to green `finished`.
3. Republish **every** post in the series, because each one shows every post's label in its cards.
4. Commit the change **on the branch the series is published from** and say in your reply if that
   branch is not the default one. A finished mark left on an unmerged side branch is lost to every
   later session: the next build from the default branch prints `unfinished` again.
5. Record the approval, with its date and the author's words, in `retrospective.md` and in memory.
   For a tick, record "review tick" and the tick's own date and build id in place of the words.

A tick that names another build is not an approval: the post changed after the author read it.
Leave the status as it is and tell the author which post, when they ticked and that it changed
since; the page already asks them to tick again. A tick the author has taken back
(`reviewed: false`) on a post that was marked finished from that tick is the author reopening
it: set `status: unfinished`, rebuild, republish every post and record it.

Before any build, compare each post's `status` with what memory and the retrospective record. If
the record says a post was approved and its header says otherwise, the source is stale: find the
branch that holds the approved version and bring it in before building, and tell the author.
A later edit by the author to a finished post leaves it finished; a new result that reopens the
post's question makes it unfinished again only when the author says so.

## 7. Before sharing

Run the checks in [references/publishing.md](references/publishing.md) (sharing, leaks,
double-blind, collaborators, where the sources live), and give the author anything that is their
call to decide.

<!--
CHANGE LOG
v17 2026-12-11: setup figure. A numbered section that reports a run with a setup of its own
  shows that setup as a figure directly above **Question.**: one numbered panel per decision
  (which items are compared, what differs between the conditions, when in a run it is measured,
  where exactly), drawn from a TOML spec by the new scripts/setupfig.py (panels flow, grid,
  timeline, strip; it warns when counts do not add up, a grouping has no stated rule, or a panel
  marks nothing). "The post" bullet; step 3 and step 4 done-criteria; step 6 adds it to
  unfinished posts; figures.md "The setup figure"; writing.md "Section layout"; AUTHOR_GUIDE.md;
  the init skeleton. The author, on part 9 of the metacognition series, asked for "Better
  visually explanation of experimental setup before the Question point paragraph", and pointed
  at that post's section 9 figure, which "visualises the decisions": "Follow this pattern and
  make it generic." That figure had been made on the prompt "Add a plot to explain the section 9
  setup, to understand the episodes considered, reading positions, etc." setupfig.py redraws it
  from a spec of about 50 lines.
v16 2026-12-11: the labelled core opens on **Question.**: one plain sentence saying what the
  section sets out to find, never dropped, with its answer opening the first paragraph after the
  core (writing.md "Section layout"; step 3 done-criteria; step 6 adds it to an older post from
  the section's lead-in or the record, never from the result; AUTHOR_GUIDE.md; the init
  skeleton). The author, on part 9 of the metacognition series: "Examples like section 5 is not
  understandable. Current structure has model, dataset, evaluation. Add a question section".
  That section listed its data, models and counts without saying what it was asking.
v15 2026-12-11: review tick. Every unfinished post's page shows its owner a box, "I have reviewed
  this post: mark it finished" (assets/review_tick.html, one self-contained block placed by build.py review_box under the banner of any template; the build fails an unfinished post without it); ticking it saves one record
  in the page's database with the post's build id (build.py build_id), and Claude reads the
  ticks before any build (`build.py review`, step 6, publishing.md "The review tick") and treats
  a matching tick as the author's approval. The author: "it would be easier to allow a finished
  review tick/button on the claude.ai blog post", to "make reviewing and manual approval easier".
  First used on parts 5-8 of the metacognition series; the author's tick on part 8 was saved from
  the page and read back the same day.
v14 2026-12-09: each numbered section has a labelled core: one paragraph each for **Dataset.**,
  **Model.** (or **Model and training.**) and **Evaluation.**, where relevant, with the
  explanation before or after (writing.md "Section layout"; step 3 done-criteria; step 6 regroups
  an older post without rewording it; AUTHOR_GUIDE.md; the init skeleton). The author: "the
  layout is very scattered, and paragraphs are explaining in a less structured way"; the labels
  are "to allow me to quickly locate where the information lies so I can find it and give my
  comments".
v13 2026-12-09: no tables in a post; every result is a figure, and build.py flags a table. The
  author: "avoid using tables, always use visualisations over tables".
v12 2026-12-09: series cards and the meta line carry each part's experiment numbers (header line
  `experiments:`; build.py exp_label, a build check for a missing line). The author found "Part i"
  alone misleading and confusing: it did not match the idea map at the top of the page, and a part
  could not be mapped to the experiment that was run.
v11 2026-12-05: this file was darkroom/SKILL.md, the whole skill. It moved here, with scripts/, assets/ and its
  references, when darkroom was split into the sub-skills blog and slides; the workflow itself is
  unchanged. The shared rules and the router are in ../../README.md, the shared readout rules in
  ../../references/figures.md.
v10 2026-11-27: approval trigger. When the author approves a post it is marked `status: finished`
  without asking, the label turns green (build.py, template.html), every post is republished and
  the mark is committed on the series' branch; a status check runs before every build. The author
  found parts 1-4 of the metacognition series labelled unfinished three weeks after approving
  them: the mark had been committed on a side branch that was never merged.
v9 2026-11-24: work history (history.py) required as every post's closing figure: task boxes with
  why and found, arrows with the reason for the follow-up. Taken from the lens-history figure in
  part 5 of the metacognition series, which the author liked for summarising the actions taken;
  the author chose "end only" and "every post".
v8 2026-11-24: nodes carry the experiment number (exp), at the author's request, as a callback
  and a tracker; it is the one internal id allowed in a post.
v7 2026-11-24: the idea map is a graph (lanes, branches, dead ends, revisions, loops, post bands)
  with status marks and a credence meter; sentences only for the question and the refuter. The
  author found v6 a list, not a map, and too dense: "use visual cues, revert to complete and
  concise text when have to".
v6 2026-11-24: idea map (ideamap.py) replaces the radial question map (mindmap.py, removed) as each
  post's opening figure. The author disliked the radial map: it made each post a fresh context.
v5 2026-11-19: skills/slides now builds a browser-edited web deck (Slides artifact), exported to .pptx at the end.
v4 2026-11-18: new sub-skill skills/slides (markdown deck -> template-styled .pptx / Google Slides).
v3 2026-10-30: readout rules and cold read replace "no axis titles"; ylabel/xlabel on chart blocks,
  and the build fails an unreadable chart block. The author found figures hard to read without them.
  Explaining text goes above its figure, made explicit at the author's request.
v2 2026-10-27: question map (mindmap.py) as each post's opening figure, abstraction ladder,
  minimal-figure limits; taken from the metacognition-drift series maps the author liked.
Outstanding minor issues: ideamap.py takes lanes from the spec, it does not untangle crossings itself; text widths are estimated.
  setupfig.py places a flow's groups in one row per branch and does not nest a second split; a setup that needs a panel
  outside its four kinds is drawn by hand in the same style.
-->
