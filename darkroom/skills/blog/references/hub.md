# Numbers from the results hub

For a series with `hub = "../hub/build/numbers.json"` under `[series]` in `blog.toml`. The path is
relative to `blog.toml`. `project:hub` defines the numbers and says which are current and approved.

| To show | Write |
|---|---|
| A result in the closing | `{{result: SteerOutcomeTwo}}` |
| A result elsewhere in the text, never in a caption | `{{num: SteerOutcomeTwo}}` |
| The values of a chart line | `series: performative = {{series: SteerOutcome}}` |
| A comparison the text makes, watched by the build | `<!-- check: SteerOutcomeThree > SteerOutcomeTwo -->` |
| A setup value that looks like a result | `{{setting: 50%}}`, as before |

The page shows the value as the hub prints it. A bar chart whose series comes from the hub prints the
same digits on its bars. A check may also read `A - B >= 5` or `Low > 0`; it
compares the printed numbers. Put one beside every sentence in the closing that says higher, lower,
best or no difference.

**What the build says**

- `CHECK`: a name that is not in the hub, a result typed by hand, a chart with typed values, a
  comparison that is false. Fix the text, or define the number in the hub.
- `NOTE ... not ready`, on an unfinished post: these numbers are out of date, unstamped or not yet
  approved. Tell the author which are out of date, and why (`hub/build/STATUS.md`).
- On a finished post the same is a `CHECK`: a number moved after the approval. Tell the author; the
  post needs their eyes again.

A chart of values that are not the project's own, such as a cited paper's, says so in a line
`typed: values from Smith et al. 2025` inside the block. In `charts.py`, take values from `HUB`, which the
build sets: `HUB.series("SteerOutcome")`, `HUB.shown("Name")`, `HUB.data("Name")`. The build cannot see
numbers typed there, and cannot see a result written in words. Reread for both.

Each build writes `numbers_used/<part>.json`, the numbers on that page as the author reads them. Commit
it, never publish it: it is what `hub.py approve --used` takes when the author approves the post.

**Moving a series to the hub** (only when the author asks): define each number, replace the typed
values, build, and compare every value with the old page. List each one that differs. An unfinished
post can move at any time; a finished one only with the author's word.
