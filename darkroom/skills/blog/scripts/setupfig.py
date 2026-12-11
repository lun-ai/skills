"""darkroom: draw a section's setup figure as an SVG, in the series' style.

    python setupfig.py fig/name-setup.toml     # writes fig/name-setup.svg, prints checks

The setup figure sits directly above a section's **Question.** paragraph. It draws the decisions
the setup made, one numbered panel per decision, so a reader sees what is compared, and when and
where it is measured, before reading what was asked. It holds what went in, never what came out.

Four kinds of panel. A figure uses only the ones its section has a decision for, from the widest
decision to the narrowest, each panel zooming into the one before:

    flow      which items are compared: from everything that was run down to the groups
    grid      what differs between the conditions: one row per thing, one column per condition
    timeline  when in one run the measurement is taken: one square per step, the measured ones marked
    strip     where exactly: a row of cells zoomed into one moment, the measured ones marked

Spec (TOML). `groups` names what the section compares; each group keeps one colour in every panel,
and the same colour in the result figure that follows.

    groups = ["used metadata", "did not"]

    [[panel]]
    kind = "flow"
    title = "which episodes are compared"          # the question this panel settles, lower case
    by = "grouped by the model's own closing answer"                  # what made the groups
    left_out = "4 not grouped: 3 gave no closing answer, 1 had no usable predictions"
    [[panel.step]]                                 # left to right, from everything that was run
    n = 40
    label = "Qwen episodes"
    sub = "in the pilot"                           # optional second line
    [[panel.step]]
    n = 28
    label = "wrote"
    sub = "predictions"
    [[panel.branch]]                               # optional split before the groups, one row each
    label = "thinking off"
    n = 8
    counts = [3, 5]                                # one per group, in the order of `groups`
    [[panel.branch]]
    label = "thinking on"
    n = 20
    counts = [15, 1]
    # with no branch, give `counts = [...]` on the panel itself. Like `by` and `left_out`, it goes
    # above the first [[panel.step]]: a key written below a [[...]] header belongs to that table

    [[panel]]
    kind = "grid"
    title = "what a test sample's record holds"
    columns = ["with the visit code", "without it"]   # the conditions; a column keeps its colour
    quiet = ["withheld"]                              # cell values drawn faint
    rows = [["gene activity, 32,830 values", "kept", "kept"],
            ["visit code", "kept", "removed"]]        # a row that differs is drawn in colour
    note = "optional line under the panel"

    [[panel]]
    kind = "timeline"
    title = "when in an episode the lens is read"
    steps = 22                                     # squares drawn: a sketch of one run
    unit = "each square is one turn: the model writes code, it runs, the output comes back"
    first = "turn 1"
    last = "last turn"
    then = "then the closing question"             # optional: what follows the run
    gives = ['"Yes"', '"No"']                      # optional: what then puts a run in each group
    [[panel.mark]]
    at = 5                                         # which square, counted from 1
    text = "the model's code first prints the clinical fields: the lens is read on the next request"
    sub = "early in the run · requests of 2,500 to 15,000 tokens"     # optional faint line

    [[panel]]
    kind = "strip"
    title = "where in that request the lens is read"
    cells = ["… what the code printed", "end of output", "↵", "turn start", "assistant", "…", "last token"]
    then = "the model's reply"                     # optional: what comes after the last cell
    note = "optional line under the panel"
    [panel.marks]                                  # the measured cells, and what each one is
    "end of output" = "the marker that ends the printed output"
    "assistant" = "the token naming the model's turn"
    "last token" = "the last token before the reply"

Fix every warning, then look at the picture: `rsvg-convert -o /tmp/setup.png fig/name-setup.svg`.
In the post: `<!-- svg: fig/name-setup.svg | caption -->`, directly above **Question.**
"""
import html
import itertools
import math
import re
import sys
import textwrap
import tomllib
from pathlib import Path

INK, MUTED, RULE, PAPER, GREY = "#1e1d1a", "#6a665d", "#d9d3c6", "#fffdf9", "#aaa498"
GROUP = ["#a9502c", "#3e6a88", "#8a6a9e"]  # one per compared group or condition, in order
MARK = "#6f7f38"  # where a measurement is taken, and nothing else
W, M, CH = 900, 20, 0.6  # width, margin, width of a monospace character in font sizes
MAX_PANELS, MAX_WORDS, MAX_TITLE_WORDS, MAX_MARKS, MAX_STEPS, MAX_ROWS = 4, 260, 8, 4, 24, 8
CIRCLED, LETTERS = "①②③④", "abcdefgh"
INTERNAL = re.compile(r"\w_\w|\w/\w|\.(py|md|json|toml|csv|tsv|yaml|pt|sh)\b")


def tw(s, size):
    return len(str(s)) * size * CH


def r(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


class Svg:
    def __init__(self):
        self.o, self.words, self.right = [], [], 0

    def text(self, x, y, s, fill=INK, size=12, anchor="start", weight=400):
        s = str(s)
        self.words.append(s)
        end = x + tw(s, size) * {"start": 1, "middle": 0.5, "end": 0}[anchor]
        self.right = max(self.right, end)
        self.o.append(f'<text x="{r(x)}" y="{r(y)}" fill="{fill}" font-size="{size}" text-anchor="{anchor}" '
                      f'font-weight="{weight}">{html.escape(s, quote=False)}</text>')

    def box(self, x, y, w, h, fill=PAPER, stroke=RULE, op=1.0, sw=1.2, dash=""):
        self.right = max(self.right, x + w)
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.o.append(f'<rect x="{r(x)}" y="{r(y)}" width="{r(w)}" height="{r(h)}" rx="4" fill="{fill}" '
                      f'fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def line(self, x1, y1, x2, y2, stroke=RULE, sw=1.0):
        self.o.append(f'<line x1="{r(x1)}" y1="{r(y1)}" x2="{r(x2)}" y2="{r(y2)}" stroke="{stroke}" stroke-width="{sw}"/>')

    def arrow(self, x1, y1, x2, y2):
        self.line(x1, y1, x2, y2, GREY, 1.4)
        a = math.atan2(y2 - y1, x2 - x1)
        bx, by = x2 - 7 * math.cos(a), y2 - 7 * math.sin(a)
        dx, dy = 4 * math.sin(a), -4 * math.cos(a)
        self.o.append(f'<path d="M{r(x2)},{r(y2)} L{r(bx + dx)},{r(by + dy)} L{r(bx - dx)},{r(by - dy)} z" fill="{GREY}"/>')

    def lines(self, x, y, s, chars, fill=MUTED, size=10.5, step=14):
        rows = textwrap.wrap(str(s), max(12, int(chars))) or [""]
        for k, row in enumerate(rows):
            self.text(x, y + k * step, row, fill, size)
        return y + (len(rows) - 1) * step


def colour(i):
    return GROUP[i % len(GROUP)]


def _adds_up(parts, whole, what, explained, warn):
    """The parts of a count either make the whole, or the figure says where the rest went."""
    if whole is None or not parts:
        return
    got = sum(parts)
    if got > whole:
        warn.append(f"{what}: the parts make {got}, more than the {whole} they come from")
    elif got < whole and not explained:
        warn.append(f"{what}: {whole - got} of {whole} are not accounted for; say where they went in `left_out`")


def _only(tables, allowed, where):
    """A key written below a [[...]] header lands in that table: stop, and say where it belongs."""
    for t in tables:
        stray = sorted(set(t) - set(allowed))
        if stray:
            raise SystemExit(f"{where}: `{stray[0]}` is not a key of this table. A panel's own keys go "
                             f"above its first [[panel.…]] header; move `{stray[0]}` up")


def flow(p, top, groups, s, warn):
    steps, branches = p.get("step", []), p.get("branch", [])
    name = p.get("title", "flow")
    if not steps:
        raise SystemExit(f"flow panel '{name}' needs at least one [[panel.step]]")
    _only(steps, ("n", "label", "sub"), f"{name}, a [[panel.step]]")
    _only(branches, ("n", "label", "counts"), f"{name}, a [[panel.branch]]")
    cy, x = top + 22, M
    for i, st in enumerate(steps):
        head = f"{st['n']:,} {st['label']}" if "n" in st else st["label"]
        sub = st.get("sub", "")
        w = max(120, tw(head, 12) + 28, tw(sub, 11) + 28)
        s.box(x, cy - 22, w, 44)
        s.text(x + w / 2, cy - 4 if sub else cy + 4, head, anchor="middle")
        if sub:
            s.text(x + w / 2, cy + 12, sub, MUTED, 11, "middle")
        x += w
        if i < len(steps) - 1:
            s.arrow(x, cy, x + 36, cy)
            x += 38
    ns = [st["n"] for st in steps if "n" in st]
    if any(b > a for a, b in itertools.pairwise(ns)):
        warn.append(f"{name}: the counts along the steps go up; a flow only narrows")
    last_n = steps[-1].get("n")
    rows = branches or ([{"counts": p["counts"]}] if "counts" in p else [])
    explained = bool(p.get("left_out"))
    if branches:
        _adds_up([b["n"] for b in branches if "n" in b], last_n, name, explained, warn)
    if rows and not groups:
        warn.append(f"{name}: counts are given but the figure has no `groups` to name them")
    if groups and rows and not p.get("by"):
        warn.append(f"{name}: say what put an item in a group (`by`); the grouping is a decision")
    labels = [f"{c:,} {g}" for row in rows for c, g in zip(row.get("counts", []), groups)]
    chip_w = max([110] + [tw(t, 12) + 28 for t in labels])
    bw = max([0] + [tw(f"{b['label']}: {b.get('n', '')}", 12) + 28 for b in branches])
    chips_x = x + 42 + bw + 20 if branches else x + 38
    pitch, low = 74, cy + 22
    for k, row in enumerate(rows):
        ry = cy + k * pitch
        if branches:
            s.arrow(x, cy + (12 if k else 0), x + 40, ry)
            s.box(x + 42, ry - 16, bw, 32)
            head = f"{row['label']}: {row['n']:,}" if "n" in row else row["label"]
            s.text(x + 42 + bw / 2, ry + 5, head, anchor="middle")
            s.arrow(x + 42 + bw, ry, chips_x - 2, ry)
        else:
            s.arrow(x, ry, chips_x - 2, ry)
        counts = row.get("counts", [])
        if groups and len(counts) != len(groups):
            warn.append(f"{name}: {len(counts)} counts for {len(groups)} groups")
        _adds_up(counts, row.get("n", last_n), f"{name}, {row.get('label', 'the groups')}", explained, warn)
        for j, (c, g) in enumerate(zip(counts, groups)):
            cx = chips_x + j * (chip_w + 8)
            s.box(cx, ry - 12, chip_w, 24, fill=colour(j), stroke=colour(j), op=0.2)
            s.text(cx + chip_w / 2, ry + 4, f"{c:,} {g}", anchor="middle")
        low = max(low, ry + 16)
    note_x = chips_x if rows else M
    chars = (W - M - note_x) / (10.5 * CH)
    if p.get("by"):
        low = max(low, s.lines(note_x, cy + (32 if rows else 44), p["by"], chars) + 2)
    if p.get("left_out"):
        y0 = cy + (len(rows) - 1) * pitch + 30 if len(rows) > 1 else low + 14
        low = max(low, s.lines(note_x, y0, p["left_out"], chars) + 2)
    return low


def grid(p, top, groups, s, warn):
    name, cols, rows, quiet = p.get("title", "grid"), p["columns"], p["rows"], set(p.get("quiet", []))
    cells = [c for row in rows for c in row[1:]]
    cw = max([150] + [tw(c, 12) + 28 for c in cells + cols])
    x0 = W - M - len(cols) * cw - (len(cols) - 1) * 40
    if max(tw(row[0], 12) for row in rows) + M > x0 - 10:
        warn.append(f"{name}: a row label runs into the columns; shorten it")
    if len(cols) > len(GROUP):
        warn.append(f"{name}: {len(cols)} columns; more than {len(GROUP)} conditions have no colour of their own")
    if len(rows) > MAX_ROWS:
        warn.append(f"{name}: {len(rows)} rows; keep the rows that differ and at most a few that do not")
    for k, c in enumerate(cols):
        s.text(x0 + k * (cw + 40) + cw / 2, top + 12, c, anchor="middle", weight=600)
    s.line(M, top + 24, W - M, top + 24)
    differs_any = False
    for i, row in enumerate(rows):
        if len(row) != len(cols) + 1:
            raise SystemExit(f"grid panel '{name}': row {i + 1} needs a label and {len(cols)} cells")
        ry, differs = top + 36 + i * 34, len(set(row[1:])) > 1
        differs_any |= differs
        s.text(M, ry + 17, row[0], weight=600 if differs else 400)
        for k, c in enumerate(row[1:]):
            x = x0 + k * (cw + 40)
            if differs:
                s.box(x, ry, cw, 26, fill=colour(k), stroke=colour(k), op=0.3)
            elif c in quiet:
                s.box(x, ry, cw, 26, fill="none", stroke=RULE, dash="4 3")
            else:
                s.box(x, ry, cw, 26, fill=GREY, stroke=GREY, op=0.22, sw=0)
            s.text(x + cw / 2, ry + 17, c, MUTED if c in quiet and not differs else INK, anchor="middle")
    if not differs_any:
        warn.append(f"{name}: no row differs between the columns, so the grid shows no decision")
    low = top + 36 + len(rows) * 34 - 6
    if p.get("note"):
        low = s.lines(M, low + 22, p["note"], (W - 2 * M) / (10.5 * CH)) + 2
    return low


def timeline(p, top, groups, s, warn):
    name, n, marks = p.get("title", "timeline"), p["steps"], sorted(p.get("mark", []), key=lambda m: m["at"])
    sw, gap, x0, y0 = 26, 4, 40, top + 30
    _only(marks, ("at", "text", "sub"), f"{name}, a [[panel.mark]]")
    if n > MAX_STEPS:
        warn.append(f"{name}: {n} squares; draw at most {MAX_STEPS}, as a sketch of one run")
    if not marks:
        warn.append(f"{name}: no [[panel.mark]], so the timeline shows no decision")
    if len(marks) > MAX_MARKS:
        warn.append(f"{name}: {len(marks)} marks; more than {MAX_MARKS} cannot be told apart")
    hot = {m["at"] for m in marks}
    if any(a < 1 or a > n for a in hot):
        warn.append(f"{name}: a mark's `at` is outside 1 to {n}")
    for i in range(n):
        on = i + 1 in hot
        s.box(x0 + i * (sw + gap), y0, sw, sw, fill=MARK if on else PAPER, stroke=MARK if on else RULE, op=0.35 if on else 1)
    end = x0 + n * (sw + gap)
    first, last, unit = p.get("first", ""), p.get("last", ""), p.get("unit", "")
    s.text(x0, y0 - 10, first, MUTED, 10.5)
    s.text(end, y0 - 10, last, MUTED, 10.5, "end")
    s.text((x0 + end) / 2, y0 - 10, unit, MUTED, 10.5, "middle")
    if not unit:
        warn.append(f"{name}: say what one square is (`unit`)")
    elif tw(unit, 10.5) / 2 > (end - x0) / 2 - max(tw(first, 10.5), tw(last, 10.5)) - 10:
        warn.append(f"{name}: `unit` runs into the labels at the ends; shorten it")
    base, deepest = y0 + sw + 36, 0
    placed = []
    for j, m in enumerate(marks):
        cx = x0 + (m["at"] - 1) * (sw + gap) + sw / 2
        nxt = x0 + (marks[j + 1]["at"] - 1) * (sw + gap) + sw / 2 - 8 if j + 1 < len(marks) else W - M
        rows = textwrap.wrap(m["text"], max(12, min(34, int((nxt - cx - 26) / (11 * CH))))) or [""]
        if len(rows) > 3:
            warn.append(f"{name}: mark {j + 1} needs {len(rows)} lines; say it in three, or move the marks apart")
        s.line(cx, y0 + sw, cx, y0 + sw + 22, MARK, 1.4)
        s.text(cx - 8, y0 + sw + 40, CIRCLED[j % len(CIRCLED)], MARK, 16, weight=600)
        for k, row in enumerate(rows):
            s.text(cx + 14, base + k * 15, row, size=11)
        deepest = max(deepest, len(rows))
        placed.append((cx, m))
    low = base + (deepest - 1) * 15 + 2 if marks else y0 + sw + 6
    if any(m.get("sub") for _, m in placed):
        low = base + deepest * 15 + 3
        for cx, m in placed:
            if m.get("sub"):
                s.text(cx + 14, low, m["sub"], MUTED, 10.5)
        low += 2
    if p.get("then"):
        ex = end + 10
        s.arrow(ex - 6, y0 + sw / 2, ex + 14, y0 + sw / 2)
        s.text(ex + 22, y0 - 10, p["then"], MUTED, 10.5)
        gives = p.get("gives", [])
        if gives and len(gives) != len(groups):
            warn.append(f"{name}: {len(gives)} `gives` for {len(groups)} groups")
        for j, (g, grp) in enumerate(zip(gives, groups)):
            s.text(ex + 22, y0 + 10 + 16 * j, f"{g} → {grp}", colour(j), 11)
    return low


def strip(p, top, groups, s, warn):
    name, cells, marks = p.get("title", "strip"), p["cells"], p.get("marks", {})
    x, y, legend = 40, top + 10, []
    if any(not isinstance(v, str) for v in marks.values()):
        raise SystemExit(f"{name}: [panel.marks] maps a cell to what it is, in words. A panel's own keys "
                         "(`then`, `note`) go above [panel.marks]")
    for key in marks:
        if cells.count(key) != 1:
            warn.append(f"{name}: the marked cell '{key}' must appear exactly once in `cells` (found {cells.count(key)})")
    if not marks:
        warn.append(f"{name}: no cell is marked, so the strip shows no decision")
    if len(marks) > len(LETTERS):
        warn.append(f"{name}: {len(marks)} marked cells; more than {len(LETTERS)} cannot be told apart")
    for c in cells:
        w, on = max(34, tw(c, 11.5) + 22), c in marks
        s.box(x, y, w, 34, fill=MARK if on else PAPER, stroke=MARK if on else RULE, op=0.3 if on else 1, sw=1.6 if on else 1.2)
        s.text(x + w / 2, y + 22, c, size=11.5, anchor="middle")
        if on:
            letter = LETTERS[len(legend) % len(LETTERS)]
            s.text(x + w / 2, y + 54, letter, MARK, 13, "middle", 600)
            legend.append((letter, marks[c]))
        x += w + 6
    if p.get("then"):
        s.text(x + 8, y + 22, "→ " + p["then"], MUTED, 11)
    low = y + 34 + (24 if legend else 6)
    for k, (letter, what) in enumerate(legend):
        low = y + 88 + k * 18
        s.text(40, low, f"{letter}  {what}", size=11)
    if p.get("note"):
        low = s.lines(40, low + 30, p["note"], (W - 40 - M) / (10.5 * CH), step=15)
    return low + 2


KINDS = {"flow": flow, "grid": grid, "timeline": timeline, "strip": strip}


def build(spec):
    s, warn = Svg(), []
    groups, panels = spec.get("groups", []), spec.get("panel", [])
    if not panels:
        raise SystemExit("the spec has no [[panel]]")
    if len(panels) > MAX_PANELS:
        warn.append(f"{len(panels)} panels; more than {MAX_PANELS} is two figures, or a setup to split")
    if len(groups) > len(GROUP):
        warn.append(f"{len(groups)} groups; more than {len(GROUP)} have no colour of their own")
    y = 0
    for i, p in enumerate(panels):
        kind, title = p.get("kind"), p.get("title", "")
        if kind not in KINDS:
            raise SystemExit(f"panel {i + 1}: kind must be one of {', '.join(KINDS)}")
        if not title:
            warn.append(f"panel {i + 1}: no title; say which decision it shows (which, what, when, where)")
        elif len(title.split()) > MAX_TITLE_WORDS or title.endswith(".") or title[0].isupper():
            warn.append(f"panel {i + 1}: the title is a short lower-case clause of at most {MAX_TITLE_WORDS} words, no full stop")
        if i:
            s.line(M, y, W - M, y)
            y += 2
        s.text(M, y + 26, f"{i + 1}  {title}" if len(panels) > 1 else title, size=13, weight=600)
        before = s.right
        s.right = 0
        y = KINDS[kind](p, y + 44, groups, s, warn) + 12
        if s.right > W - 6:
            warn.append(f"panel {i + 1} ({title}): runs {round(s.right - W + 6)} px past the right edge; shorten its words")
        s.right = max(s.right, before)
    n_words = sum(len(t.split()) for t in s.words)
    if n_words > MAX_WORDS:
        warn.append(f"{n_words} words; over {MAX_WORDS} the figure reads as text. Cut a note or a panel")
    for t in s.words:
        if INTERNAL.search(t):
            warn.append(f"'{t}' looks like a path or an internal name; use the post's words")
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {r(y)}" width="100%" '
            f'style="max-width:100%;height:auto" font-family="IBM Plex Mono, DejaVu Sans Mono, monospace" font-size="12">\n'
            f'<rect width="{W}" height="{r(y)}" fill="{PAPER}"/>')
    return "\n".join([head, *s.o, "</svg>"]) + "\n", warn, n_words


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = Path(sys.argv[1])
    svg, warn, n_words = build(tomllib.loads(src.read_text()))
    out = src.with_suffix(".svg")
    out.write_text(svg)
    print(f"wrote {out}  ({n_words} words)")
    for w in warn:
        print("  warn:", w)
    print("  ok: now look at the picture" if not warn else "  fix the warnings, then look at the picture")


if __name__ == "__main__":
    main()
