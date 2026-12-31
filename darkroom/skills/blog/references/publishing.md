# Printing and sharing

## Publishing

- Publish each `site/<part>/index.html` with the Artifact tool. Pass the figures it uses through
  `files` (published path `fig/name.png`, source path under the series folder). Use an icon such as
  `article`.
- **The first publish creates the link; every later publish of the same file path keeps it.** Write
  each link into `blog.toml` (`url = …`), rebuild so the series cards link to each other, and
  republish every post.
- **After any change to any post, republish every post of the series, not only the one you
  edited.** Each page shows every part's title, experiment numbers and label in its series cards,
  and the cards of unfinished posts carry those posts' build ids. A page left behind compares a
  tick with an old build id, so it keeps saying `unfinished`, and it misses posts added since.
- Record the links and the series folder in memory, so a later session can resume.

## The review tick

The tick is one self-contained block, `assets/review_tick.html` (styles, box and script), which
the build places under the banner whatever template the series uses; the build fails an
unfinished post without it. Every post that is not `status: finished` is built with a box under its label, "I have reviewed
this post: mark it finished". The page shows it only to its owner, so readers of a shared post
never see it. Ticking it saves one record in the page's own database, at `review/state`:
`{reviewed: true, build: "<build id>", at: "<time>"}`. The build id is a short hash of the post's
title and rendered body, so a tick names the version the author read. It does not change when
only the status, the date or the series cards change.

A tick that names the live build also turns that page's own label and its own series card to
`finished` at once, and unticking turns them back. In a series with a review ledger (below) the
same tick turns that post's card on every other post too. All of this happens in the owner's
view only: the stored pages and the source's `status` change when Claude acts on the tick
(below). So a page that looks finished to the author is not proof that the approval was carried
through; read the tick and the source.

Switching it on, once per post, with the artifact tools:

1. `read_declaration` on the page, then `declare_capabilities` with the page's whole declaration
   plus `"db": {"rules": [{"path": "review", "read": "owner", "write": "owner"}]}`. The rule keeps
   the record readable and writable by the owner alone. On a new page, publish first and declare
   after; on a page that is already live, declare first and then publish the page that holds the
   box.
2. Publish the built page. On an older live page that carries another tool's wrapper, add the
   tick with one `edit_version` insertion instead: the whole block from `<style>` to `</script>`
   that follows the banner in the built `site/<part>/index.html`, placed after the banner's
   closing `</div>` on the live page.
3. Read the tick once (`db_get`, path `review/state`). `exists: false` means the page answers and
   nothing is ticked yet.

A page that uses the database gets no automatic preview picture on its card in the author's
artifact gallery or in link previews (the platform takes no screenshot of such a page); say so
once, in those words. The author can set a picture from the page's Share menu.
A finished post needs no box and no database: its page is built without the box.

Reading the ticks, before any build:

1. `build.py review <series>/blog.toml` prints each post's status, build id and link. It writes
   nothing.
2. For each post that is not finished, `db_get` with the page's slug and path `review/state`.
3. `reviewed: true` and the same build id: the author approved this post. Run "When the author
   approves a post" in SKILL.md. `reviewed: true` and another build id: not an approval; tell the
   author the post changed after their tick. `exists: false` or `reviewed: false`: no review yet.
   A refusal that says the page declares no database: the page predates the tick, so switch it on.

Never write `review/state` yourself: the record stands for the author's own act.

## The review ledger

Each post is its own page with its own database, and no page can read another page's. Without
more, a tick on part 3 shows on part 3 alone: the author moves to part 4 and its card for part 3
still reads `unfinished`. The review ledger carries the tick across. It is one more page per
series, `site/reviews/index.html`, which every build of a series of two or more posts writes
from `assets/review_ledger.html`. It has one database, with a copy of each post's tick at
`ticks/<part>`.

While any post of the series is unfinished, every post, the finished ones too, is built with
one block under its series cards (`assets/review_series.html`, placed by build.py
`review_series`). The block shows nothing, ever: it has no height and no text. For the page's
owner it loads the ledger out of sight, as a live embed; this post hands the ledger its own tick, the ledger answers with every post's tick, and each unfinished
card whose tick names that post's live build (the card's `data-build`) reads `finished`.
Readers get none of it: the block does nothing unless the viewer owns the page, and the
ledger's records are readable by the owner alone. The cards are the whole display. Do not give
the block a visible box, list, link or note: the author asked for the labels to follow the tick
and for nothing else on the page. It is pinned to the top of the window with no height, because
an embed that is scrolled out of view, or hidden outright (opacity 0, a 1px box), does not load.

**The ledger must be shared as widely as the most widely shared post.** A page shows an embed
only if everyone who can open the page can open the embedded page too, and that holds for the
owner's own view: on a post shared by public link, a private ledger is refused ("This artifact
can't be shown here. Sharing settings don't allow it."). The block then drops the embed without a word and the cards
keep their built labels, so nothing on the page says why. Claude cannot change sharing, so when any post is
shared, ask the author to share the ledger the same way from its Share menu, and say what that
exposes: the ledger page itself, which tells any other visitor only that the ticks are shown
to the author; the records stay owner-only under the `ticks` rule.

Switching it on, once per series:

1. Build, then publish `site/reviews/index.html` as a new artifact titled "Review ledger:
   <series name>", with `contract` set to the current runtime contract version. It starts
   private, which is enough while every post is private; see the sharing rule above.
2. `declare_capabilities` on it with
   `"db": {"rules": [{"path": "ticks", "read": "owner", "write": "owner"}]}`.
3. Write its link into `blog.toml` as `reviews = "…"` under `[series]`, rebuild, and republish
   every post. A post page whose contract reads `0.0.0` is republished with `contract` set to
   the current version, or nothing embeds.
4. Check it as the author would, or ask them to: open two posts, tick one, open the other. The
   ticked post's card reads `finished` there, and nothing else on either page has changed.
   Open one post at each sharing level the series has: on a post shared more widely than the
   ledger the cards do not follow the tick, and the fix is the ledger's sharing.

Rules that keep it honest:

- The ledger's copies are for display. The record Claude reads and acts on is still each post's
  own `review/state`; never read an approval from the ledger, and never write `ticks/…` yourself.
- A tick made before the series had a ledger reaches it the next time the author opens that
  post. Until then the other posts do not show it.
- The ledger page is the same for every build. Republish it only when
  `assets/review_ledger.html` changes; a republish keeps its database.
- Once every post is finished the build leaves the block out, and the ledger is simply unused.
- The embed needs the Claude web or desktop app; where embeds do not run, the cards keep
  their built labels.

## The edit loop: dodge and burn

0. Read the review ticks (above) and act on any approval before changing a file.
1. `git status` and `git diff` the post files. Commit the author's edits **on their own** before
   touching anything ("Blog part 2: user edits").
2. Read the diff. Check every changed number and every new factual claim against its source. Report
   mismatches with the numbers; fix a factual error in a separate commit the author can revert.
3. Apply only the requested changes, plus factual fixes and the regrouping and rewording that
   SKILL.md step 6 asks for. List every change, including typo fixes.
4. Build, read the checks, republish every post of the series (see above).
   Commit the rebuilt pages.

## Where the sources live

- The pages are hosted on claude.ai and stay up if the machine or session that built them goes
  away. **The sources do not.** Keep the series folder in git and tell the author when the branch
  is unpushed or on a disk without backup.
- Use an extra branch or worktree only when the author asks for one.

## Before anyone else reads it

- **Sharing.** Pages are private until shared from each page's Share menu; Claude cannot change
  sharing. Share every post in a series, or the series links lead to a private page. Ask the author
  to open each link in a private window.
- **Leaks.** The build's check flags HTML comments, author notes and placeholders. Also read the
  posts for internal paths, internal set names and notes addressed to the author.
- **Double-blind review.** Flag any post that describes a paper under anonymous review.
- **Collaborators.** Flag unpublished results or data produced with others; sign-off is the
  author's call.
- **A personal website.** If the author wants the posts on their own site, ask the session working
  on that site how it takes posts (framework, front matter, asset folder), export to that format
  rather than dropping in standalone pages, strip HTML comments, and let the author merge and
  publish.
