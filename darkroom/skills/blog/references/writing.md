# Writing the posts

Read before drafting and before every edit pass. Every rule here was a correction an author made.

## Own words, simple words

**The most important writing rule.** The author reads a post as its reviewer: to follow where the
project is going from a high level, check the results, and approve them. A post they have to
decode fails, even when every fact in it is right.

- **Write it in your own words.** Read the record, make sure you understand it, then explain it
  as you would to a colleague from another field. Never paste or lightly edit a sentence from a
  plan, a log, a results file, a commit or a paper: those were written for someone inside the
  work. If you cannot say it simply, you have not understood it yet; go back to the source.
- **Simple words.** Use the everyday word when it says the same thing: "use" for "leverage",
  "test" for "operationalise". Explain a technical term in a few words the first time it appears
  in a post, then keep that same term. Say what a metric means where its first number appears.
- **Simple sentences.** One idea per sentence, most under about 20 words. Split a sentence that
  needs a semicolon, brackets or a second "which". Say who did what: "we removed the labels",
  not "label removal was performed".
- **Clear structure.** A paragraph opens on its point and stays on it, in about four sentences or
  fewer. Say what was done before the numbers. Give only the numbers the point needs, and say
  what is being compared with what.
- **High level first.** The opening section tells the reviewer, in three or four sentences and
  before the idea map, what was asked, what was done and what it led to, and points to the closing
  for what came out. The closing gives the results at the same level. Each part comes from the
  record or the author.
- **Simple never means looser.** Keep every number, condition and limit that changes the meaning.
  Rewording adds no claim, reason or interpretation that the source does not hold.

An example, made up to show the difference:

> From the log: "Ablating retrieval yields a 9-pt accuracy degradation (0.81→0.72) on the
> held-out split, n=200, single seed."
>
> In the post: "We asked the model the same 200 questions twice, once with a literature search and
> once without. The questions had been kept aside and not used before. It answered 81% correctly
> with the search and 72% without it. We ran each version only once."

**Whose words.** This rule covers text Claude writes. Sentences the author wrote or edited stay
as they are. Quoted prompts, model answers and dataset examples stay exact, marked as quotes, with
a plain sentence before them saying what to look for.

**Reread before building.** Read the draft once as someone who has seen only this post. Rewrite
each sentence you had to read twice. Then check every reworded sentence against its source.

## Story

- **One post per question.** Split a long effort into a series where each post answers one question
  the author actually asked, in the order they asked it. A post's `#` title is that question.
- **Diary order.** Sections run in the order the work happened. Section titles carry dates as a
  progress record: `## 4. Steering the model's internal state (6–12 Sep 2026)`.
- **The author's narrative wins.** If the author states the story ("first I saw X, so I tried Y"),
  restructure to it. Do not impose a thesis they did not choose.
- A post the author has approved, in words or with the review tick on its page, is marked
  `status: finished`, at once and without asking (SKILL.md step 6); nothing else sets that status.
- Unfinished work is marked `status: unfinished`, not padded into a result. A preliminary result
  goes in the closing as "not settled, because"; a teaser says only what was built and what comes next.

## Section layout

The author reviews a post by going to one fact and commenting on it. Each numbered section
therefore keeps its facts in the same places, under the same words.

- **A labelled core.** A numbered section that reports a run holds its facts in up to four
  paragraphs, in this order, each opening on its label in bold with a full stop:
  - `**Question.**` What this section sets out to find, as one plain question, with a second
    sentence only when the question needs it: what is compared with what, or what each answer
    would look like. A reader who opens the post at this section can follow it, so it names its
    things in full ("the field that records the visit", not "the leak" or "the measure") and
    leans on no earlier section. It asks; it holds no result and no number that came out.
  - `**Dataset.**` What the data was: where it came from, how many items, how it was split or
    filtered.
  - `**Model.**` Which model or models, and everything set on them: prompts, tools, budgets,
    settings. When something was trained or fine-tuned the label is `**Model and training.**`
    and the paragraph also gives the training data, the objective and the schedule.
  - `**Evaluation.**` The procedure: what is compared with what, how it is scored (metric, judge,
    baseline, number of runs) and what the values mean ("50% is a coin toss"). It describes the
    setting and holds **no result**: a reader could have written it before the run.
- **One point per paragraph, one paragraph per point.** A fact about the data is in the Dataset
  paragraph and nowhere else in the section; the same for the others. The labels are these
  exact words in every post, so the author can find one by eye or by search.
- **The paragraphs of the core sit together**, one paragraph for each label. Nothing comes between
  them. Why the step was taken, and what finding led to it, is ordinary text **before** the core.
- **No result section inside a section.** After the core come only an example (`**Example
  input.**`) and the figures. There is no paragraph of results, answers, meaning or limits, under
  a label or without one. The figure shows the result and its caption says what to see; the words
  about it go in the closing. The build fails a section with any other text after its core.
- **The question is answered in the closing.** Each section's Question has its answer there, in a
  sentence that could stand as a reply to it. A post whose closing never returns to a question it
  asked is not understandable, however complete its figures are.
- **The Question is never dropped.** Every section that reports a run asked something, so it
  always has a Question paragraph, and one question only: a section that asks two things is two
  sections. Take what was asked from the record (the experiment's registered question, the plan,
  the section's own lead-in sentence) or from the author, and put it in simple words. Where the record does not say what was
  being asked, leave a `<!-- YOUR THINKING: what was this step asking? -->` prompt in its place
  and say so in the reply; a question is a reason, and it is never made up to fit the result.
- **Only where relevant**, for the other three. Drop a label the section has nothing for: a
  section with no model has no Model paragraph. When a point is unchanged from an earlier section, keep the label and say
  so in one sentence ("**Dataset.** The same hard set as section 2."), so the place is never
  empty. Sections that report no run (the opening, the closing, `## How the work unfolded`, a teaser, the
  references) carry no labels.
- The Dataset, Model and Evaluation paragraphs state what was used and how it was measured, never what came out. A
  reason or an interpretation does not go in them; it goes in the text before the core, or in the closing, where the rule on sourced reasoning applies.

## The closing: the only result section

The author finds this block very useful when reviewing: it is where they read the results and
check that the post answered what it asked. Every post that reports a run has exactly one, and it
is the overall description of the results.

- **Heading and place.** `## What the results say, in plain words`, unnumbered, straight after the
  last numbered section and before any "What was not tested here" and `## How the work unfolded`.
  (`## The two questions, answered`, in earlier posts, is read as the same section.)
- **Shape.** One short paragraph per question, in the order the post asks them: the opening's
  questions, and any section Question they do not already cover. Each starts with the question in
  bold, in a few words, then the answer in the first word or sentence: yes, no, partly, how much,
  or "not settled, because". Then what it is compared with, and the number that carries the answer
  where one is needed. Two or three sentences each, and no more.
- **Only what the post already showed.** No new result and no advice. Meaning only where the record
  or the author states it. Say how far the answer reaches ("in the four fields we tested").
- **At most three result numbers per question.** See "Result numbers" below.

The shape, with made-up content:

> **Does the search help?** Yes, on these 200 questions. The model answered 81% correctly with it
> and 72% without it.
>
> **Does it help on every topic?** Not settled. Two of the five topics had fewer than ten questions.

## Prose

- **Paragraphs, not bullets**, for anything that explains. In a numbered section, why the step was
  taken goes before the labelled core; what came out goes in the closing. Bullets only for true
  lists, such as enumerated traits or three named checks.
- **Setup in the labelled paragraphs, not the heading.** Dates in headings; what was asked under
  **Question.**, sets under
  **Dataset.**, models and budgets under **Model.**, judges and metrics under **Evaluation.**
- **Reasoning is sourced or asked for.** Use the reasons the record gives (plan files, decision
  notes, commit messages). Where only the author knows why, leave an unpublished
  `<!-- YOUR THINKING: … -->` prompt. Never invent a motive.
- **Plain words for settings.** "the run where the agent could search the literature", not an
  internal arm name or dataset code. Internal set names (`failset110`) become descriptions ("the
  hard set").
- Keep the author's voice when editing: change only what was asked or what is factually wrong. Fix
  plain typos when asked, and list every change.

## Captions: one short, plain sentence

The author does not read a block of numbers under a figure, and neither does a reader of a public
report. A caption helps someone see the figure; it does not report the result again.

- **One sentence, in your own words**, saying what to see. A second short one only when the figure
  cannot be read without it. At most 30 words.
- **No result numbers**: no values, ranges, intervals or counts. They are on the marks, and the few
  that matter are in the closing.
- **No extra results.** What the figure does not show (another measure, a side check, a baseline)
  does not go under it. Say what the marks mean on the axis or the legend, and how the score was
  made in the Evaluation paragraph.

✓ "The performative vector pushes answers towards the wanted result, and more so at the higher strength."
✗ "Performative on outcome: +14.9 (+7.2 to +22.6) at strength 2 and +27.3 (+20.6 to +34.3) at
strength 3. The opposite score fell by 10.6 and 19.8 points, and coherence by 4.2 and 8.2."

The build reports `CHECK` for a caption that is too long or holds a result number, on every kind of
figure.

## Result numbers: at most three per result point

The author reads results from the figures. The closing says what they show and names only the
numbers a reader must remember. Outside the closing there is no
result section, and a caption holds no result numbers ("Captions" above). Elsewhere, such as in the
reason for a step, they are not limited and need no macro.

- **At most three in each result point.** A result point is one answered question: from its bold
  question to the next one. The closing as a whole has no limit. Fewer is better. Keep the number
  that answers the question and the one it is compared with; leave the rest on the figures' marks, never in their captions. Where many numbers say the same
  thing, say the pattern ("nearly always, in all three models").
- **With a results hub, write the name:** `{{result: SteerOutcomeTwo}}`. The build fills in the value
  and flags a typed one ([hub.md](hub.md)). The next point is for a series without a hub.
- **Each one is a macro.** Write `{{result: 87.2% | results/e001/summary.json, evidence over
  outcome}}`. The page shows only `87.2%`; the source after the bar is never published, and it is
  what the number is checked against. One macro holds one number, or one count such as `41 of 41`.
- **A setup number that looks like a result** (a percentage, a decimal, "8 of 10") is written
  `{{setting: 50%}}` in the closing and in an Evaluation paragraph. It is not counted. Never use it
  to get a result past the limit or into a section.

**The build enforces it.** On a post that is not finished it reports `CHECK` for:

- any text after a section's setting that is not an example or a figure, or a heading or bold label
  such as "Results" or "Findings" anywhere but the closing;
- a result-like number in an Evaluation paragraph;
- no closing, two closings, or one that is not straight after the last numbered section;
- in the closing, a fourth result number in one result point, a result with no source, or a result-like number with
  no macro.

A finished post gets a NOTE instead. The build cannot see a result in words inside a setting
paragraph, in the text before the Question or in an example paragraph, or a bare count in the
closing ("wins in 41 scenarios"). Reread for those.

## Numbers

- **Every number traces to a source file.** Re-derive at least one headline number from raw
  outputs before the first draft. When the author edits a number or a claim, check it against the
  source before publishing. If the record contradicts the author's memory, say so with the numbers.
- **No tables in a post.** Draw the comparison instead (shared figures.md, "A visualisation, never
  a table"), with the values printed on the marks. In a working file that keeps a table:
- **One value per table cell.** Flatten composite cells ("0.418 (29/61, 17/38)") into separate
  columns or rows.
- Report what was measured. Interpretation is the author's; when it is added, it is theirs or it is
  a recorded takeaway, clearly worded as such.
- When a source supports a narrower claim than a sentence makes ("best overall" vs "best on one
  set"), narrow the sentence.

## References

- **No code in posts.** No file paths, line numbers, script, plan or job names, "Source:" captions
  or row IDs. The exception is the experiment number (`E004`): it stays on the idea map and where a
  section reports that experiment, so the author can track it. One link to the public repo, in the footer and where the project is first named.
- **Citations are checked, never recalled.** Take metadata from the project's own bibliography,
  the DOI or ACL Anthology page, arXiv, or the publisher. If a page cannot be read, keep the
  author's link and leave an unpublished TODO for the title. Do not guess.
- Cite inline as author–year links, and add a `## References` list at the end of the post.
- Keep two findings from two sources apart, even when the author's note merges them.

## Framing for a reader with a purpose

When the posts support an application or a talk, change only framing sentences: name the area the
work already touches, in the reader's vocabulary. Add no claims and no flattery. Re-read every
framing sentence against the results ("tested" vs "began", "only" vs what was actually done).
