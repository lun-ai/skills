# Writing the posts

Read before drafting and before every edit pass. Every rule here was a correction an author made.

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
  appears as a teaser: what was built, the numbers, and why it is not a result yet.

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
  - `**Evaluation.**` How it was scored (metric, judge, baseline, number of runs) and the
    numbers that came out.
- **One point per paragraph, one paragraph per point.** A fact about the data is in the Dataset
  paragraph and nowhere else in the section; the same for the others. The labels are these
  exact words in every post, so the author can find one by eye or by search.
- **The paragraphs of the core sit together.** Nothing comes between them. The explanation (why
  the step was taken, what the result means, what it led to) is ordinary unlabelled paragraphs
  before the core, after it, or both. The result figure follows the text that explains it, as
  before.
- **The setup is shown before the question is asked.** When the section's setup is its own, its
  setup figure sits directly above `**Question.**`, with nothing between the two, so the
  question's terms ("the episodes that used the metadata", "the last token") already have a
  picture when the reader meets them. The order of a section is then: why the step was taken;
  one sentence saying how to read the setup figure, naming its panels in order ("The diagram
  shows the setup in three steps: which episodes are compared, at which two moments of an
  episode the lens is read, and at which tokens of the conversation."); the setup figure; the
  core; the answer; the result figure. What the figure draws and when a section needs none is
  in figures.md, "The setup figure".
- **The figure does not replace the paragraphs.** Dataset, Model and Evaluation still state in
  words everything the setup figure draws, because the author finds a fact by its label. The
  figure and the paragraphs give the same counts and the same names for the same things.
- **The question is answered.** The first paragraph after the core opens on the answer to the
  section's Question, in a sentence that could stand as a reply to it: yes, no, how much, or
  "not settled, because". The Evaluation paragraph gives the numbers; this sentence says what
  they answer. A section whose text never returns to its question is not understandable, however
  complete its numbers are.
- **The Question is never dropped.** Every section that reports a run asked something, so it
  always has a Question paragraph, and one question only: a section that asks two things is two
  sections. Take the wording from the record (the experiment's registered question, the plan,
  the section's own lead-in sentence) or from the author. Where the record does not say what was
  being asked, leave a `<!-- YOUR THINKING: what was this step asking? -->` prompt in its place
  and say so in the reply; a question is a reason, and it is never made up to fit the result.
- **Only where relevant**, for the other three. Drop a label the section has nothing for: a
  section with no model has no Model paragraph. When a point is unchanged from an earlier section, keep the label and say
  so in one sentence ("**Dataset.** The same hard set as section 2."), so the place is never
  empty. Sections that report no run (the opening, `## How the work unfolded`, a teaser, the
  references) carry no labels.
- The Dataset, Model and Evaluation paragraphs state what was used and what was measured. A
  reason or an interpretation does not go in them; it goes in the explanation, where the rule on sourced reasoning applies.

## Prose

- **Paragraphs, not bullets**, for anything that explains. Around a section's labelled core
  (above): why the step was taken before it, the answer to its question, what the result means
  and what led to the next step after it. Bullets only for true lists, such as enumerated traits or three named checks.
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
