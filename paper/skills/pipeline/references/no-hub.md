# A paper without a hub

For a manuscript that already has its own build and no `hub/`. Leave that build in place: moving it is
the author's decision. If the author wants the hub, install it (`project:guide`), define the paper's
numbers there and follow the main skill.

1. **A skill of the repository's own** in `.claude/skills/` gives the paths, the command and the
   numbers to check. Follow it first; this file fills the gaps.
2. **Find the parts:** the main `.tex`, what it `\input`s and includes, the scripts that write those
   files, and the build (`update_manuscript.sh`, a `Makefile`). A repository with `make paper-*`
   targets comes from an earlier version of this skill: its `paper/README.md` describes it, and its
   ledger is `numbers_source/paper_numbers.tsv`.
3. **Regenerate** with the build. Then confirm that every included table and figure was rewritten.
   List any that no script in the build writes: those can be stale without a sign.
4. **Trace every number in the text** to a generated table, a ledger row or a script's output. Report
   each one with its line, the text's value, the source's value and whether they match. Recompute sums
   and percentages.
5. **Read the wording** as [wording.md](wording.md) says, over the whole text. Check that every `\ref`
   has a label and every `\cite` an entry.
6. **Report** what was regenerated, each mismatch, and what could not be traced. Change nothing in the
   text without the author.
