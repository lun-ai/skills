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

**In your own words, simply.** The author reads the post as its reviewer: to follow the project's
direction from a high level, check the results and approve them. Explain the work in your own
words, with simple words, short sentences and a clear structure; never paste from the record. This
is the most important writing rule, set out first in
[references/writing.md](references/writing.md), "Own words, simple words".

`SKILL_DIR` below is this sub-skill's folder (`darkroom/skills/blog`). Build with:

```
uv run --no-project --with markdown==3.7 python "$SKILL_DIR/scripts/build.py" <series>/blog.toml
```

**Where the numbers come from.** In a project with a `hub/` folder, set
`hub = "../hub/build/numbers.json"` under `[series]` in `blog.toml`. Every result number, chart value and
comparison then comes from the hub by name ([references/hub.md](references/hub.md)), and a wrong or stale
number is fixed in `project:hub`, never in the post. A project without one keeps typed values with their
source; do not convert a finished series unasked. `project:guide` is the entry point for the whole project.

**Resume first.** If a `blog.toml` for this work exists (check memory and the project), skip to
step 6.

## The post

Every print has the same plain shape, in the manner of a research post on anthropic.com: a light
page, a meta line, a question for a title, and prose carrying the results.

- Title: the question the post answers. Above it, the meta line ("Research diary · Part 2 of 3 ·
  date"); below it, the series name when it differs from the title.
- An undated opening section that picks up where the previous post stopped, says why the question
  matters, says in three or four plain sentences what was asked, what was done and what it led to, and
  ends on the post's **idea map** (see step 4), then numbered sections in the order
  the work happened, **each with its dates in the heading**:
  `## 4. Steering the model's internal state (6–12 Sep 2026)`.
- **Each numbered section has a labelled core**, so the author can go straight to a fact and
  comment on it: up to four paragraphs, in this order, each opening on its label in bold,
  `**Question.**`, `**Dataset.**`, `**Model.**` (`**Model and training.**` when something was
  trained) and `**Evaluation.**`. All four describe the setting; none holds a result. The Question says in one plain sentence what the section sets
  out to find, so the three after it have something to be read against; it is never dropped,
  and the post's closing answers it. One point per paragraph, the
  paragraphs together, one of the other three labels dropped only when the section has nothing
  for it. Why the step was taken goes in ordinary paragraphs before the core. After it
  come only an example and the figures, with **no result text**: a section never has a result section. The full rule is in
  [references/writing.md](references/writing.md), "Section layout".
- Paragraphs, not bullets, and **no tables**. Each step's key result sits in **one** figure: a
  chart, a diagram or a ranked list, with axes a newcomer can read, the values printed on the
  marks, and a caption of one short, plain sentence with no result numbers. Anything that would have been a table is drawn
  (the shared figures.md says how); two or three numbers go in the sentence. The caption
  says what to see; the words about the result go in the closing. Many sections need no figure.
- **One result section per post: the closing**, `## What the results say, in plain words`, straight
  after the last numbered section. It answers each question the post asked, in bold, in two or
  three plain sentences, with **at most three result numbers per question**, each written as
  `{{result: Name}}` when the project has a results hub, or `{{result: 87.2% | source}}` when it has none. Captions carry none. The build fails a post
  with result text inside a section, with no closing or more than one, or with a fourth number
  under one question
  ([references/writing.md](references/writing.md), "The closing" and "Result numbers").
- Unfinished work: `status: unfinished`, and a short closing teaser rather than a result. The page
  shows an amber `unfinished` label and, to the author alone, a **review tick**: a box under the
  label that reads "I have reviewed this post: mark it finished". Once the author approves the
  post, by ticking the box or in words, it is `status: finished`, the label is green and the box
  is gone (see "When the author approves a post" under step 6).
- A last section, `## How the work unfolded`, that holds the post's **work history** (see
  step 4) under one short paragraph saying how to read it. It comes after the closing result section (and any
  "What was not tested here") and before any teaser and the references. Every post has one.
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

Find everything the project tried: the hub's `STATUS.md` and setup files, or an older dashboard, plan files, result folders, commits, deleted plans.
For a large project, send a read-only subagent to sweep for pieces you have not read. Write
`retrospective.md` in the series folder. It is a **working file, never published**: pieces in date
order, each with its setup, results and plain-words problems, why it was done and what its
finding prompted next, so the author can recall the work.
Re-derive one headline number from raw outputs.

Done when every piece of work has a date, a setup, a result, a reason and a note of what it led
to (or a mark that the record does not say); one number has been re-derived;
and nothing new was run.

## 2. Choose the story

Use the `plan:grilling` skill. One question at a time, each with a recommendation: audience, where it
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

Done when the draft has had the reread in writing.md ("Own words, simple words") and no sentence is
pasted from the record, the opening says what was asked and done, the closing is the only result section and answers
every question the post asks,
every numbered section that reports a run has its labelled core (a Question, then
Dataset, Model and Evaluation as far as each applies) with no result text after it, every number in the drafts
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

Second, one **work history** per post, drawn with `scripts/history.py`, in the post's last
section. The idea map opens the post on the series; the work history closes it on the actions
taken in this post. It is one connected diagram that says, for each task, why it was done, what
it found, and why that finding prompted the follow-up work.

Then the result figures: built-in chart blocks first, then `visual:lieflat-charts`, `visual:excalidraw-diagram` or
`visual:answer-me-with-html`.

Done when each post opens on an idea map whose shape shows how the post follows from the earlier
ones, with no sentence a mark could replace, whose question the sections answer and whose
refuting conditions and credence came from the record or the author, each post closes on a work
history whose tasks match its sections and whose reasons came from the record or the author,
each figure makes
one point, carries no title or source text, has a caption of one short, plain sentence with no result numbers, and matches the
numbers in the text, each data chart passes the cold read in the shared figures.md.

## 5. Print

Build. Every post must report `ok`. Publish and link the posts as
[references/publishing.md](references/publishing.md) describes, and record the links in
`blog.toml` and in memory. Switch on the review tick of every post that is not finished
(publishing.md, "The review tick"), and tell the author it is there: they review on the page and
tick the box, with no message to write. In a series of two or more posts, also publish the
series' **review ledger** once and link it in `blog.toml` (publishing.md, "The review ledger"):
it is what makes a tick on one post show on the series cards of every other post, so the label
does not fall back to `unfinished` when the author moves to the next page.

Done when every post is published, the series cards link to each other, every unfinished post's
page answers a read of its review tick, a series with an unfinished post has its review ledger
linked (the build fails while two posts are live without one), and the author has every link.

## 6. Dodge and burn

**Read the review ticks first**, every time you come back to a series: on "rebuild", on "check
the reviews", and before any build or republish. Run `build.py review <series>/blog.toml` for
each post's status and build id, then read the tick of every post that is not finished, as
[references/publishing.md](references/publishing.md), "The review tick", describes. A tick whose
build id matches is the author's approval: run "When the author approves a post" below for that
post before anything else, because a rebuild after an edit changes the build id and the tick
would no longer name what is on the page. Say in your reply which posts were ticked.
A series that predates the review ledger (`build.py review` prints "review ledger (not
published…)") gets one on this visit, as publishing.md, "The review ledger", describes.

The author edits the markdown and says "rebuild". Run the edit loop in
[references/publishing.md](references/publishing.md): commit the author's edits on their own,
check what they changed, apply only what was asked plus factual fixes, rebuild, republish, commit.

A post whose numbered sections lack the labelled core (writing.md, "Section layout") gets it on
the next rebuild: move each sentence about the data, the model or the scoring under its label,
keep the author's wording, leave the reason for the step before it, and move result text to the closing. It is
a regrouping, not a rewrite: no sentence is added, dropped or reworded beyond the joins, and the
reply lists each section that was regrouped. A label with nothing in the section's text to fill
it is left out and named in the reply, never filled from memory.

A section that has the other labels and no `**Question.**` gets one on the next rebuild. This
is the one label that may need a new sentence. Take it from the section's own lead-in where
that already says what was being asked, moving the sentence under the label, or from the
question the project's record registers for that experiment. Where neither says it, leave the
`<!-- YOUR THINKING -->` prompt writing.md gives; never write a question back from the result.
Then check that the closing answers it. The reply lists, for each section, the question and where its
wording came from, so the author can correct any that is not what they were asking.

An **unfinished** post that is hard to read, with text pasted from the record, long sentences or
unexplained terms, is reworded on the next rebuild, as writing.md, "Own words, simple words",
describes. Reword only sentences Claude wrote; the commit history shows which the author edited.
Where it does not show, treat the sentence as the author's and suggest the change in the reply.
Keep every number and claim, commit the rewording on its own, and list the sections it touched. A
finished post is reworded only when the author asks.

An unfinished post with result text inside its sections (the build's `CHECK` lists each place) is
brought in line on the next rebuild. Move that text into the closing, adding the closing if there
is none, then shorten it there to at most three result numbers per question, as macros. Text on why the next step
was taken moves in front of the next section's core, and limits move to "What was not tested
here". This holds for sentences the author wrote too, changing only what the move needs. A number
that does not fit stays on a figure's marks or leaves the post; it never goes into a caption. The reply quotes the new closing and lists every
number removed and where it can still be read.

An unfinished post with a heavy caption (the build's `CHECK`) gets a new one on the next rebuild,
written as writing.md, "Captions", describes. A result that was only in the caption is dropped from the
post, or goes in the closing when it answers a question there. The reply lists what was dropped.

A post that still holds a table gets a figure in its place on the next rebuild, as the shared
figures.md describes; the build flags each table it finds. A post that still opens on a radial question map (a centre question with one-word branches) gets
an idea map in its place on the next rebuild, as step 4 describes. A post with no work history
gets one, and one that is not under `## How the work unfolded` moves there. When a post's result changes,
its node's status in every later post's map and the credence are checked too.

Done when the author's commit and yours are separate, every changed number was checked, and every
change you made is listed in your reply.

**When the author approves a post.** Approval is the trigger, and it needs no further question.
It comes in two forms, and each is enough on its own. The author says a post is approved,
reviewed, finished or good to go ("part 3 is approved", "parts 1-4 are reviewed and finished",
"looks good, done"). Or the author ticks the review box on the post's page, and the tick names
the build that the current source gives. Only the page's owner can tick it, so a tick is the
author's act; never write the tick's record yourself. Then, in the same turn:

1. In a series that reads a hub, record the approval of the numbers first:
   `hub.py approve --used <series>/numbers_used/<part>.json --evidence "<words or tick, date, build id>"`,
   then rebuild. If it refuses because a value changed since the author read the post, treat it like a
   tick that names another build. If a number is not up to date, ask the author: rerun, or accept it
   with their reason.
2. Set `status: finished` in the header of each approved post, and only those. Never set it on
   your own judgment, and never on a post the author has not named or plainly included.
3. Rebuild. The post's label and its series card turn from amber `unfinished` to green `finished`.
4. Republish **every** post in the series, because each one shows every post's label in its cards.
5. Commit the change **on the branch the series is published from** and say in your reply if that
   branch is not the default one. A finished mark left on an unmerged side branch is lost to every
   later session: the next build from the default branch prints `unfinished` again.
6. Record the approval, with its date and the author's words, in `retrospective.md` and in memory.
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
v23 2026-12-31: review ticks not carried across. The scientific personas series went live with no review
  ledger, because the build only printed a NOTE, and its pages were republished one at a time, so
  their cards held old build ids that no tick could match. The build now fails when two posts are
  live and the series has no ledger, and says to republish every post after any edit
  (build.py; publishing.md "Publishing" and the edit loop). The author: "When the review tick is checked in a
  page, it is not synchronised when I switch to other pages."
v22 2026-12-30: light captions. One short, plain sentence of at most 30 words with no result numbers
  (writing.md "Captions"), checked by build.py heavy_captions on every kind of figure. v20 had said
  result numbers were not limited "in a caption for example", and that a number cut from the text
  "must be on a figure first"; part 3 of the persona series then came back with a block of numbers
  under each figure. Both lines are gone. The author: "I'm not going to read through every number",
  "The caption should be relatively lighter weight and in comprehensible language in your own words".
v21 2026-12-30: a series can read the results hub (project:hub): {{result: Name}}, {{num: Name}},
  {{series: Name}} and check comments; typed results fail there, stale or unapproved numbers fail a
  finished post, and approving a post approves its numbers. Series without a hub build as before.
v20 2026-12-30: one result section. Only the closing, "What the results say, in plain words", says
  what came out, with at most three result numbers per answered question, as {{result: value | source}} macros. A numbered
  section holds its setting, examples and figures; Evaluation describes the procedure only.
  build.py result_guard enforces it by structure: any other text after a section's setting fails.
  The author, on part 2 of the persona series: "[Evaluation is] not meant for a section to
  describe the results", then "Each individual section should not have a result section ... Have
  only one result section i.e. what the results say", "No limit on result number outside the
  result section", and on the cap "One result point 3 number limit". Two caps the author gave
  earlier the same day, three per section and then ten in the closing, are replaced by this.
v19 2026-12-29: own words, simple words. writing.md opens on the rule: explain the work in your own
  words, simple words, simple sentences, clear structure, a high-level summary in the opening, and
  a reread before building; step 3 done-criteria; step 6 rewords unfinished posts, Claude's
  sentences only. The author: "Sometimes when I look at the blog, I find it difficult to parse",
  and "make sure in the blog you put in your own words". Before this the skill asked for plain
  names for settings only. research-dashboard already asked for short sentences and everyday
  words, not for own words; it was left unchanged.
  Same day: the short closing (writing.md "The short closing"; the post shape; steps 3 and 6;
  AUTHOR_GUIDE.md; the init skeleton). The author: "I sometimes find the short closing to be very
  useful", remembered as "What the results say, in plain words", and "a pattern that we need to
  preserve for the future". Taken from "The two questions, answered" in part 1 of the persona series.
v18 2026-12-22: review ledger. A tick now shows on the series cards of every post, not on its
  own page alone. Each post keeps its tick in its own page's database, which no other page can
  read; the build now writes one ledger page per series (assets/review_ledger.html to
  site/reviews/index.html, linked as `reviews` in blog.toml) and puts a block under every post's
  series cards (assets/review_series.html, build.py review_series) that shows the ledger to the
  owner as a live embed, hands it this post's tick and takes every post's tick back; cards carry
  data-part and data-build. Still the owner's view only, and Claude still reads each post's own
  review/state. The author, on the enzyme series: "the review finish to unfinished worked only
  for that page and not broadcasted. when i change to another page, the unfinished label is
  reverted." Tested in the author's Chrome on private copies of the built parts 3 and 4 of that
  series with a test ledger: a tick on part 3 read finished on part 4's cards after moving
  there, and unticking it read unfinished again. Rolled out the same day to parts 1 to 5 of
  that series, where the three public posts refused the private ledger: a post shows an embed
  only if all its viewers can open it, the owner's view included. The block now says so to the
  owner in one line, and publishing.md asks for the ledger to be shared as widely as the posts.
  Later the same day the block was made invisible. The author, seeing the ledger box under the
  cards: "This is not what I asked. ... You're just adding additional components. These are not
  really informative. Just make sure when I go onto the other page, the unfinished remain
  unfinished and the finished review pages are updated accordingly." The block now has no
  height, no text and no note when refused; it is pinned to the top of the window because a
  hidden embed (opacity 0 in a 1px box, or scrolled out of view) did not load in the test.
  Retested on the same private copies: tick and untick on part 3 reached the ledger without
  scrolling, and part 4's card followed, with nothing added to either page.
v17 2026-12-17: a review tick turns the page's own label and series card to finished at once, in
  the owner's view only (assets/review_tick.html; publishing.md "The review tick"). Carrying the
  approval through the series is unchanged. The author asked for the tick to update the
  "finished" label by itself. Tested in headless Chromium on part 13 of the metacognition series.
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
-->
