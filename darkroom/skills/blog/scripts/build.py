"""darkroom: develop markdown posts into a styled, linked blog series.

    uv run --no-project --with markdown==3.7 python build.py init <dir> --series "Name" --parts 3
    uv run --no-project --with markdown==3.7 python build.py <dir>/blog.toml
    uv run --no-project --with markdown==3.7 python build.py review <dir>/blog.toml

`init` scaffolds blog.toml, one markdown file per post, fig/ and AUTHOR_GUIDE.md.
Building writes <dir>/site/<out>/index.html for every post and prints checks.
`review` builds nothing: it prints each post's status, its build id and its link, to compare with
the review tick the author may have left on the published page (SKILL.md step 6).
The author-facing rules (what is published, chart blocks, figures) are in AUTHOR_GUIDE.md.
"""
import argparse
import hashlib
import html
import importlib.util
import json
import math
import re
import shutil
import sys
import textwrap
import tomllib
from datetime import date
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
SKIP_SECTIONS = ("important notes", "open points", "notes for the build")
SERIES_CLS = ["s1", "s2", "s3", "s4", "s0"]


# ------------------------------------------------------------------ chart primitives
# Minimal marks, clear readouts: no chart titles, a legend only when there is more than one
# series, and axes named in plain words. The caption carries the message, not the axis definitions.

def _t(x, y, s, cls="tick", anchor="start"):
    return f'<text class="{cls}" x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}">{html.escape(str(s))}</text>'


def _fmt(v, step=None):
    if step is not None:
        frac = f"{step:.10f}".rstrip("0").split(".")[1]
        return f"{v:.{len(frac)}f}"
    return f"{v:.2f}" if abs(v) < 10 else f"{v:.0f}"


def _ticks(lo, hi, target=5):
    """Round tick values inside [lo, hi], about `target` of them."""
    mag = 10 ** math.floor(math.log10((hi - lo) / target))
    best = None
    for step in (m * mag for m in (1, 2, 2.5, 5, 10, 20)):
        first = math.ceil(lo / step - 1e-9) * step
        vals = [round(first + k * step, 10) for k in range(int((hi - first) / step + 1e-9) + 1)]
        score = (abs(len(vals) - target), -step)
        if best is None or score < best[0]:
            best = (score, vals, step)
    return best[1], best[2]


def _axis_space(spec):
    """Wrapped y-axis title lines, and the height they and the x-axis title add to the chart."""
    ylines = textwrap.wrap(spec.get("ylabel", ""), 100)
    return ylines, 18 * len(ylines), 20 if spec.get("xlabel") else 0


def _axis_titles(spec, ylines, h):
    """The y-axis title reads horizontally above the plot, so nobody tilts their head."""
    p = [_t(0, 13 + 18 * i, line, "axis") for i, line in enumerate(ylines)]
    if spec.get("xlabel"):
        p.append(_t(360, h - 3, spec["xlabel"], "axis", "middle"))
    return p


def _unread(spec, x_required):
    """What stops a reader taking a value off this chart; `check` fails the post on it."""
    gaps = []
    if not spec.get("ylabel"):
        gaps.append("ylabel")
    if x_required and not spec.get("xlabel"):
        gaps.append("xlabel")
    if any(not label for _, label in spec.get("ref", [])):
        gaps.append("ref label")
    return f' data-unread="{", ".join(gaps)}"' if gaps else ""


def _legend(series):
    if len(series) < 2:
        return ""
    return '<div class="legend">' + "".join(
        f'<span><i class="k {c}"></i>{html.escape(n)}</span>' for n, c, *_ in series) + "</div>"


def _figure(svg, caption, legend="", wide=False):
    cap = f"<figcaption>{html.escape(caption)}</figcaption>" if caption else ""
    return f'<figure class="chartbox{" wide" if wide else ""}">{svg}{legend}{cap}</figure>'


def _nums(s):
    return [float(x) for x in re.split(r"[,\s]+", s.strip()) if x]


def chart_bars(spec):
    groups = [g.strip() for g in spec["groups"].split(",")]
    series = [(n, SERIES_CLS[i % len(SERIES_CLS)], _nums(v)) for i, (n, v) in enumerate(spec["series"])]
    # `values: as written` prints each value as it is typed in the block: a series from the results hub
    # then shows the same digits as the text
    written = [[x for x in re.split(r"[,\s]+", v.strip()) if x] for _, v in spec["series"]]
    as_written = spec.get("values", "").lower() == "as written"
    lo, hi = _nums(spec.get("y", "")) or [min(0, min(min(v) for _, _, v in series) * 1.15),
                                           max(0, max(max(v) for _, _, v in series) * 1.15)]
    ylines, ypad, xpad = _axis_space(spec)
    w, h = 720, int(spec.get("height", 260)) + ypad + xpad
    left, right, top, bot = 48, w - 12, 18 + ypad, h - 34 - xpad
    Y = lambda v: bot - (v - lo) / (hi - lo) * (bot - top)
    zero = Y(min(max(0, lo), hi))  # bars start at zero, so a value below zero hangs down from it
    gw = (right - left) / len(groups)
    bw = min(46, gw * 0.72 / len(series))
    p = _axis_titles(spec, ylines, h)
    ticks, step = _ticks(lo, hi)
    for v in ticks:
        p.append(f'<line class="grid" x1="{left}" x2="{right}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>')
        p.append(_t(left - 8, Y(v) + 4, _fmt(v, step), "tick", "end"))
    for val, label in spec.get("ref", []):
        p.append(f'<line class="ref" x1="{left}" x2="{right}" y1="{Y(val):.1f}" y2="{Y(val):.1f}"/>')
        if label:
            p.append(_t(right, Y(val) - 6, label, "tick", "end"))
    show_values = spec.get("values", "on").lower() != "off"
    for gi, g in enumerate(groups):
        cx = left + gw * (gi + .5)
        x = cx - bw * len(series) / 2
        for si, (_, cls, vals) in enumerate(series):
            v = vals[gi]
            p.append(f'<rect class="bar {cls}" x="{x:.1f}" y="{min(Y(v), zero):.1f}" width="{bw - 3:.1f}" height="{abs(zero - Y(v)):.1f}" rx="2"/>')
            if show_values:
                p.append(_t(x + (bw - 3) / 2, Y(v) - 5 if v >= 0 else Y(v) + 13, written[si][gi] if as_written else _fmt(v), "val", "middle"))
            x += bw
        p.append(_t(cx, bot + 20, g, "tick", "middle"))
    svg = f'<svg class="chart" viewBox="0 0 {w} {h}" role="img"{_unread(spec, False)} aria-label="{html.escape(spec.get("caption", "bar chart"))}">{"".join(p)}</svg>'
    return _figure(svg, spec.get("caption", ""), _legend(series))


def chart_lines(spec):
    xs = [x.strip() for x in spec["x"].split(",")]
    panels = spec["panels"] or [("", spec["series"])]
    names = []
    for _, ser in panels:
        for n, _ in ser:
            if n not in names:
                names.append(n)
    cls_of = {n: SERIES_CLS[i % len(SERIES_CLS)] for i, n in enumerate(names)}
    allv = [v for _, ser in panels for _, vals in ser for v in _nums(vals)]
    lo, hi = _nums(spec.get("y", "")) or [min(allv) * 0.95, max(allv) * 1.05]
    n = len(panels)
    ylines, ypad, xpad = _axis_space(spec)
    w, h = 720, int(spec.get("height", 280)) + ypad + xpad
    gap, left0 = 40, 50
    pw = (w - left0 - 12 - gap * (n - 1)) / n
    top, bot = (26 if any(t for t, _ in panels) else 12) + ypad, h - 34 - xpad
    Y = lambda v: bot - (v - lo) / (hi - lo) * (bot - top)
    p = _axis_titles(spec, ylines, h)
    for i, (title, ser) in enumerate(panels):
        x0 = left0 + i * (pw + gap)
        X = lambda j, x0=x0: x0 + 16 + j * (pw - 32) / max(1, len(xs) - 1)
        if title:
            p.append(_t(x0, 14 + ypad, title, "label"))
        ticks, step = _ticks(lo, hi)
        for v in ticks:
            p.append(f'<line class="grid" x1="{x0}" x2="{x0 + pw:.1f}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>')
            if i == 0:
                p.append(_t(x0 - 8, Y(v) + 4, _fmt(v, step), "tick", "end"))
        for val, label in spec.get("ref", []):
            p.append(f'<line class="ref" x1="{x0}" x2="{x0 + pw:.1f}" y1="{Y(val):.1f}" y2="{Y(val):.1f}"/>')
            if label and i == n - 1:
                p.append(_t(x0 + pw, Y(val) - 6, label, "tick", "end"))
        for j, lab in enumerate(xs):
            p.append(_t(X(j), bot + 20, lab, "tick", "middle"))
        for name, vals in ser:
            pts = _nums(vals)
            c = cls_of[name]
            p.append(f'<polyline class="line {c}" points="{" ".join(f"{X(j):.1f},{Y(v):.1f}" for j, v in enumerate(pts))}"/>')
            p += [f'<circle class="dot {c}" cx="{X(j):.1f}" cy="{Y(v):.1f}" r="3.6"/>' for j, v in enumerate(pts)]
    svg = f'<svg class="chart" viewBox="0 0 {w} {h}" role="img"{_unread(spec, True)} aria-label="{html.escape(spec.get("caption", "line chart"))}">{"".join(p)}</svg>'
    return _figure(svg, spec.get("caption", ""), _legend([(nm, cls_of[nm]) for nm in names]))


RENDERERS = {"bars": chart_bars, "lines": chart_lines}


def parse_chart_block(body):
    """key: value lines. Repeatable keys: series (`name = values`), ref (`value label`),
    panel (starts a new small multiple)."""
    spec = {"series": [], "ref": [], "panels": []}
    current = None
    for raw in body.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        key, _, val = line.partition(":")
        key, val = key.strip().lower(), val.strip()
        if key == "panel":
            current = (val, [])
            spec["panels"].append(current)
        elif key == "series":
            name, _, vals = val.partition("=")
            (current[1] if current else spec["series"]).append((name.strip(), vals.strip()))
        elif key == "ref":
            num, _, label = val.partition(" ")
            spec["ref"].append((float(num), label.strip()))
        else:
            spec[key] = val
    kind = spec.get("type", "bars")
    if kind not in RENDERERS:
        raise SystemExit(f"chart block: unknown type '{kind}' (known: {', '.join(RENDERERS)})")
    return RENDERERS[kind](spec)


# ------------------------------------------------------------------ one result section
# A post says its results in one place, the closing section (writing.md, "The closing"). A numbered
# section holds its setting and its figures. result_guard() enforces both.
#   {{result: 99.9% | where it comes from}}   a measured result; at most RESULT_CAP per result point
#                                             (one answered question) in the closing
#   {{setting: 50%}}                          part of the setup, though it looks like a result
# Only the number is published. Outside the closing, result numbers are neither counted nor capped.

RESULT_CAP = 3
CAPTION_WORDS = 30
CLOSING = re.compile(r"what the results say\b|the (?:\w+ )?questions?, answered\b", re.I)
RESULT_TITLE = re.compile(r"(?:(?:key|main|overall|our|the) )*(?:results?|findings?|outcomes?|takeaways?|answers?|conclusions?"
                          r"|what (?:we found|came out|it shows?|this shows?|the results?\b.*))\b", re.I)
CORE = re.compile(r"\*\*(Question|Dataset|Model|Model and training|Evaluation)\.\*\*")
MACRO = re.compile(r"\{\{\s*(result|setting)\s*:\s*([^{}|]+?)\s*(?:\|\s*([^{}]*?)\s*)?\}\}")
N = r"[-−+]?\d+(?:\.\d+)?"
RESULT_LIKE = re.compile(
    rf"(?<![\w.]){N}\s?%|(?<![\w.])\d+ (?:out )?of (?:the )?\d+\b|(?<![\w.]){N} (?:percentage )?points?\b"
    r"|(?<![\w.\-])[-−+]?\d+\.\d+(?!\w|[.\-]\w)")


def expand_macros(text):
    return MACRO.sub(lambda m: m.group(2), text)


def _one_number(value):
    value = re.sub(r"(?<=\d),(?=\d{3})", "", value)
    return len(re.findall(r"\d+(?:\.\d+)?", re.sub(r"(\d) (?:out )?of (?:the )?\d+", r"\1", value))) == 1


def _loose(text):
    """Numbers that look like results and are not in a macro."""
    plain = re.sub(r"\]\([^)]*\)|`[^`]*`|\b[Pp]arts? \d+ of \d+"
                   r"|\b(?:Claude|Opus|Sonnet|Haiku|Fable|GPT|Gemini|Gemma|Qwen|Llama|Mistral|DeepSeek)[ -]\d+\.\d+",
                   " ", MACRO.sub(" ", text))
    return [m.group(0) for line in plain.splitlines() if not line.startswith("#") for m in RESULT_LIKE.finditer(line)]


def heavy_captions(page):
    """Captions that are too long or carry result numbers (writing.md, "Captions"). Read from the
    built page, so it covers every figure: chart blocks, images, SVG files and charts.py."""
    problems = []
    for cap in re.findall(r"<figcaption>(.*?)</figcaption>", page, flags=re.S):
        text = " ".join(html.unescape(re.sub(r"<[^>]+>", "", cap)).split())
        why = []
        if len(text.split()) > CAPTION_WORDS:
            why.append(f"{len(text.split())} words, at most {CAPTION_WORDS}")
        if _loose(text):
            why.append(f"result numbers ({_some(_loose(text))})")
        if why:
            problems.append(f'heavy caption "{text[:40]}...": ' + " and ".join(why))
    return problems


def _some(items):
    return ", ".join(items[:8]) + (f" and {len(items) - 8} more" if len(items) > 8 else "")


def _section_results(name, body):
    """Result text inside a numbered section. Before the Question: why the step was taken. From the
    Question on: the labelled setting paragraphs, one each, then examples and figures, nothing else."""
    problems, core, last = [], False, ""
    for para in (p.strip() for p in re.split(r"\n\s*\n", body)):
        label = CORE.match(para)
        if label:
            core, last = True, label.group(1)
            if last == "Evaluation" and (_loose(para) or any(m.group(1) == "result" for m in MACRO.finditer(para))):
                shown = _loose(para) + [m.group(2) for m in MACRO.finditer(para) if m.group(1) == "result"]
                problems.append(f"{name}: possible result in the Evaluation paragraph ({_some(shown)}); "
                                "move it to the closing, or mark a setup number {{setting: ...}}")
        elif (not core or not para or para.startswith(("#", "![", "<"))
              or re.match(r"\*\*Example[^*]*\*\*", para) or re.fullmatch(r"\*\*[^*]+\*\*", para)):
            continue  # the reason for the step, a heading, a figure, an example, a caption line over a quote
        else:
            problems.append(f'{name}: text after the setting ("{" ".join(para.split())[:60]}..."); results go in the closing')
    return problems, core


def result_guard(md_text, experiments=""):
    """Problems and notes on where a post says its results (writing.md, "The closing")."""
    text = re.sub(r"<!--.*?-->", "", md_text, flags=re.S)
    captions = re.sub(r"^```chart[ \t]*\n(.*?)^```[ \t]*$",
                      lambda m: "\n\n" + "\n".join(re.findall(r"^\s*caption:(.*)$", m.group(1), flags=re.M)) + "\n\n",
                      text, flags=re.S | re.M)
    # charts, quotes and examples are not prose; in the closing a chart's caption still counts
    split = lambda t: [b.partition("\n")[::2] for b in re.split(r"^## ", _strip_quoted(t), flags=re.M)[1:]]
    problems, notes, closings, numbered = [], [], [], []
    for k, ((head, body), (_, body_caps)) in enumerate(zip(split(text), split(captions))):
        head = head.strip()
        name = f'"{head[:40]}"'
        if CLOSING.match(head):
            closings.append(k)
            found = [m for m in MACRO.finditer(body_caps) if m.group(1) == "result"]
            # a result point runs from one bold question to the next, bullets and captions included
            for point in re.split(r"^(?=\s*(?:[-*]\s+)?\*\*[^*]+\*\*)", body_caps, flags=re.M):
                n = sum(m.group(1) == "result" for m in MACRO.finditer(point))
                if n > RESULT_CAP:
                    problems.append(f'{name}: {n} result numbers in one result point ("{" ".join(point.split())[:40]}..."), at most {RESULT_CAP}')
            for m in found:
                if not m.group(3):
                    problems.append(f"{name}: result {m.group(2)} names no source")
                if not _one_number(m.group(2)):
                    problems.append(f'{name}: result macro "{m.group(2)}" must hold one number')
            if _loose(body_caps):
                problems.append(f"{name}: number(s) without a macro: {_some(_loose(body_caps))}")
            continue
        titles = [re.sub(r"^\d+\.\s*", "", head)] + re.findall(r"^#{3,6}\s+(.*)$", body, flags=re.M) \
            + re.findall(r"^\*\*([^*]+)\*\*", body, flags=re.M)
        for t in titles:
            if RESULT_TITLE.fullmatch(re.sub(r"\s*\(.*?\)\s*$", "", t).strip(" .:?")):
                problems.append(f'{name}: a result section ("{t}"); the closing is the only one')
        if re.match(r"[1-9]\d*\.", head):
            numbered.append(k)
            found, core = _section_results(name, body)
            problems += found
            if not core:
                notes.append(f"{name} has no labelled setting, so the result guard cannot read it: check it by eye")
    if numbered and (experiments or "").strip().lower() not in ("", "none"):
        if len(closings) != 1:
            problems.append(f"{len(closings)} closing result sections, exactly one is needed (## What the results say, in plain words)")
        elif closings[0] != numbered[-1] + 1:
            problems.append("the closing result section must come straight after the last numbered section")
    return problems, notes


# ------------------------------------------------------------------ numbers from the results hub
# With `hub = "../hub/build/numbers.json"` under [series], result values are never typed in a post:
#   {{result: Name}}   a result in the closing      {{num: Name}}   a result anywhere else
#   {{series: Name}}   the values of a chart line   <!-- check: A > B -->   a comparison the text makes
# project:hub builds the numbers and says which are up to date and approved.

HUB_MACRO = re.compile(r"\{\{\s*(result|num|series|setting)\s*:\s*([A-Z][A-Za-z0-9]*)\s*\}\}")
HUB_CHECK = re.compile(r"<!--\s*check:(.*?)-->", re.S)


def open_hub(root, setting):
    """The hub's ledger, read with the hub's own reader.py; None for a series without a hub."""
    if not setting:
        return None
    path = (root / setting).resolve()
    if not path.exists():
        raise SystemExit(f"blog.toml: hub = \"{setting}\" does not exist; run hub.py build")
    sys.dont_write_bytecode = True  # keep the hub folder free of __pycache__
    spec = importlib.util.spec_from_file_location("hub_reader", path.parent.parent / "reader.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.Ledger(path)


def from_hub(md_text, led):
    """The text with every hub name replaced by its value, and what is wrong with it."""
    problems = []

    def value(m):
        kind, name = m.groups()
        if name not in (led._series if kind == "series" else led.numbers):
            if kind == "setting":
                return m.group(0)
            problems.append(f"{kind} {name} is not in the hub")
            return f"[no {name}]"
        if kind == "series":  # the digits the hub prints, without unit, total or thousands commas
            return ", ".join(re.sub(r"(?: of [\d,]+)?%?$", "", led.display(n)).replace(",", "") for n in led.series_names(name))
        shown = led.display(name)
        return shown if kind == "num" else f"{{{{{kind}: {shown} | hub {name}}}}}"

    def as_written(m):
        body = m.group(1)
        if re.search(r"\{\{\s*series\s*:", body) and not re.search(r"^\s*values\s*:", body, flags=re.M):
            body += "values: as written\n"
        return f"```chart\n{body}```"

    problems += led.failed_checks(HUB_CHECK.findall(md_text))
    text = HUB_CHECK.sub("", md_text)
    text = re.sub(r"^```chart[ \t]*\n(.*?)^```[ \t]*$", as_written, text, flags=re.S | re.M)
    prose = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    typed = [m.group(2) for m in MACRO.finditer(prose) if m.group(1) == "result" and not HUB_MACRO.fullmatch(m.group(0))]
    if typed:
        problems.append(f"result(s) typed by hand: {_some(typed)}; use {{{{result: Name}}}} from the hub")
    for block in re.findall(r"^```chart[ \t]*\n(.*?)^```", prose, flags=re.S | re.M):
        lines = re.findall(r"^\s*series:[^\n]*?=(.*)$", block, flags=re.M)
        if not re.search(r"^\s*typed:\s*\S", block, flags=re.M) and any(re.search(r"\d", HUB_MACRO.sub("", x)) for x in lines):
            problems.append("a chart with typed values; use {{series: Name}}, or say why in a `typed:` line")
    return HUB_MACRO.sub(value, text), problems


def _strip_quoted(text):
    for pat in (r"^```.*?^```[ \t]*$", r"<style.*?</style>", r'<div class="prompt".*?</div>', r"<blockquote.*?</blockquote>",
                r"<details.*?</details>"):
        text = re.sub(pat, "", text, flags=re.S | re.M)
    return re.sub(r"^[ \t]*>.*$", "", text, flags=re.M)


# ------------------------------------------------------------------ markdown → html

def front_matter(text):
    meta = {}
    m = re.match(r"^---\n(.*?)\n---\n", text, flags=re.S)
    if m:
        for line in m.group(1).splitlines():
            k, sep, v = line.partition(":")
            if sep:
                meta[k.strip()] = v.split("#")[0].strip()
        text = text[m.end():]
    return meta, text


def split_sections(text):
    lines = text.splitlines()
    title = next((l[2:].strip() for l in lines if l.startswith("# ")), "Untitled")
    body, keep, started = [], True, False
    for line in lines:
        if line.startswith("# "):
            continue
        if line.startswith("## "):
            started = True
            keep = not line[3:].strip().lower().startswith(SKIP_SECTIONS)
        if started and keep:
            body.append(line)
    return title, "\n".join(body)


def preprocess(md_text, src_dir, custom):
    ph = {}

    def put(snippet):
        key = f"DARKROOMPH{len(ph)}X"
        ph[key] = snippet
        return f"\n\n{key}\n\n"

    md_text = expand_macros(md_text)
    md_text = re.sub(r"^```chart[ \t]*\n(.*?)^```[ \t]*$", lambda m: put(parse_chart_block(m.group(1))),
                     md_text, flags=re.S | re.M)

    def named(m):
        name = m.group(1)
        if name not in custom:
            raise SystemExit(f"<!-- chart: {name} --> has no function in charts.py")
        return put(custom[name]())

    md_text = re.sub(r"<!--\s*chart:\s*([\w-]+)\s*-->", named, md_text)

    def svg_include(m):
        path = (src_dir / m.group(1).strip())
        svg = re.sub(r"<\?xml.*?\?>", "", path.read_text(), flags=re.S)
        return put(f'<figure class="chartbox">{svg}<figcaption>{html.escape(m.group(2) or "")}</figcaption></figure>')

    md_text = re.sub(r"<!--\s*svg:\s*([^|>]+?)\s*(?:\|\s*(.*?))?\s*-->", svg_include, md_text)
    md_text = re.sub(r"<!--.*?-->", "", md_text, flags=re.S)
    md_text = re.sub(r"``(.+?)''", r"“\1”", md_text)

    return md_text, ph


def render(md_text, src_dir, custom):
    import markdown
    md_text, ph = preprocess(md_text, src_dir, custom)
    out = markdown.markdown(md_text, extensions=["tables", "md_in_html", "sane_lists", "toc", "fenced_code"])
    for k, v in ph.items():
        out = out.replace(f"<p>{k}</p>", v)
    out = re.sub(r'<p><img alt="([^"]*)" src="([^"]+)" ?/?></p>',
                 lambda m: f'<figure class="img"><img src="{m.group(2)}" alt="{m.group(1)}" loading="lazy">'
                           f"<figcaption>{m.group(1)}</figcaption></figure>", out)
    return re.sub(r"(<table>.*?</table>)", r'<div class="tbl">\1</div>', out, flags=re.S)


def toc(body):
    h2 = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body)
    lv = r"h[23]" if len(h2) < 3 else r"h2"
    return "".join(f'<li class="toc-{t}"><a href="#{i}">{x}</a></li>'
                   for t, i, x in re.findall(rf'<({lv}) id="([^"]+)">(.*?)</\1>', body))


def exp_label(experiments):
    """The experiments a post reports, as declared in its header (`experiments: E004, E005`).
    They are printed beside the part number, in the series cards and the meta line, so a reader
    can map a part to the experiments on the idea map. `none` means the post reports no run."""
    e = (experiments or "").strip()
    if not e:
        return ""
    return "no experiment" if e.lower() == "none" else html.escape(e)


def series_nav(parts, current, ledger=""):
    """The series cards. An unfinished post's card carries its part number and build id, which is
    what a review tick is compared with, so the review ledger can turn it to finished in the
    owner's view (review_series). `ledger` is the link of the series' review ledger."""
    if len(parts) < 2:
        return ""
    lis = []
    for k, (title, url, status, experiments, bid) in enumerate(parts, 1):
        badge = {"unfinished": ' <span class="tag preliminary">unfinished</span>',
                 "finished": ' <span class="tag positive">finished</span>'}.get(status, "")
        exps = exp_label(experiments)
        label = f'<span class="n">Part {k}{" · " + exps if exps else ""}</span>'
        mark = f' data-part="{k}" data-build="{bid}"' if status == "unfinished" else ""
        if k == current:
            lis.append(f'<li aria-current="page"{mark}>{label}{html.escape(title)}{badge}</li>')
        elif url:
            lis.append(f'<li{mark}>{label}<a href="{url}">{html.escape(title)}</a>{badge}</li>')
        else:
            lis.append(f"<li{mark}>{label}{html.escape(title)}{badge} <em>(link after first publish)</em></li>")
    return ('<nav class="series col" aria-label="Series"><h2>The series</h2><ol>'
            + "".join(lis) + "</ol>" + review_series(parts, current, ledger) + "</nav>")


def review_series(parts, current, ledger):
    """The block that carries review ticks across the series: on every post, finished ones too,
    while any post is unfinished and the series has a review ledger. A tick lives in its own
    post's database, which the other posts cannot read; this block shows the ledger to the owner
    and takes every post's tick from it (assets/review_series.html)."""
    if not ledger or not any(p[2] == "unfinished" for p in parts):
        return ""
    return ((SKILL / "assets" / "review_series.html").read_text()
            .replace("{{LEDGER}}", html.escape(ledger, quote=True)).replace("{{PART}}", str(current)).strip())


def review_ledger(name):
    """The series' review ledger: one page with one database, published once per series
    (publishing.md, "The review ledger"). It is the same for every build of the series."""
    return (SKILL / "assets" / "review_ledger.html").read_text().replace("{{SERIES}}", html.escape(name or "blog series"))


def build_id(title, body):
    """A short id of what a post says: its title and its rendered body. It is printed on the
    review tick, so a tick names the version the author read. It changes when the post's published
    text or charts change, and not when only the status, the date or the series cards do."""
    return hashlib.sha256((title + "\n" + body).encode()).hexdigest()[:12]


def review_box(status, bid):
    """The author's review tick, on every post that is not finished: one self-contained block
    (styles, box, script) from assets/review_tick.html, so it does not depend on the series'
    template. The page shows it to its owner only, and ticking it is the author's approval of
    this build."""
    if status == "finished":
        return ""
    return (SKILL / "assets" / "review_tick.html").read_text().replace("{{BUILD}}", bid).strip()


def check(page, src, root, experiments="x", status="", md_text="", hub_problems=(), not_ready=()):
    problems = list(hub_problems)
    if status == "finished" and not_ready:
        problems.append("a finished post shows numbers that are not ready: " + "; ".join(not_ready))
    guard, notes = result_guard(md_text, experiments)
    guard += heavy_captions(page)
    if status != "finished":
        problems += guard
    if status != "finished" and not ('id="review"' in page and "review/state" in page):
        problems.append("no review tick on an unfinished post (assets/review_tick.html)")
    if not (experiments or "").strip():
        problems.append("no `experiments:` line in the header (list the experiment numbers, or `none`)")
    for pat, what in [(r"\{\{", "template placeholder"), (r"<!--", "HTML comment"),
                      (r"DARKROOMPH", "chart placeholder"), (r"YOUR THINKING|TODO", "author note")]:
        if re.search(pat, page):
            problems.append(what)
    for img in re.findall(r'<img src="([^"]+)"', page):
        if not img.startswith(("http", "data:")) and not (root / img).exists():
            problems.append(f"missing figure {img}")
    n_tables = len(re.findall(r"<table[\s>]", page))
    if n_tables:
        problems.append(f"{n_tables} table(s): draw each as a figure (references/figures.md, never a table)")
    for gaps in re.findall(r'data-unread="([^"]+)"', page):
        problems.append(f"chart without {gaps}")
    print(f"  {src}: " + ("ok" if not problems else "CHECK " + "; ".join(problems)))
    if guard and status == "finished":  # approved as it is: reported, never a failure
        print(f"  NOTE {src} is finished and predates the result-section and caption rules ({len(guard)} point(s)); leave it unless the author asks.")
    if not_ready and status != "finished":
        print(f"  NOTE {src} shows {len(not_ready)} number(s) not ready for a finished post: {_some(list(not_ready))}")
    for note in notes if status != "finished" else []:
        print(f"  NOTE {src} {note}")
    return not problems


def load(toml_path):
    toml_path = Path(toml_path).resolve()
    root = toml_path.parent
    cfg = tomllib.loads(toml_path.read_text())
    s = cfg["series"]
    led = open_hub(root, s.get("hub"))
    custom = {}
    if (root / "charts.py").exists():
        spec = importlib.util.spec_from_file_location("charts", root / "charts.py")
        mod = importlib.util.module_from_spec(spec)
        mod.HUB = led  # charts.py takes its values from here: HUB.series("Name")
        spec.loader.exec_module(mod)
        custom = getattr(mod, "CHARTS", {})
    everywhere = set(led.used) if led else set()  # charts.py may read values as it loads
    loaded, hub = [], []
    for post in cfg["posts"]:
        meta, text = front_matter((root / post["source"]).read_text())
        title, md_text = split_sections(text)
        info = {"problems": [], "used": set(everywhere)}
        if led:
            led.used.clear()
            md_text, info["problems"] = from_hub(md_text, led)
            info["used"] |= led.used
        hub.append(info)
        loaded.append((post, meta, title, md_text))
    return root, s, custom, loaded, led, hub


def review(toml_path):
    """Print, for every post, what a review tick is compared with. Nothing is written."""
    root, s, custom, loaded, led, hub = load(toml_path)
    for k, (post, meta, title, md_text) in enumerate(loaded, 1):
        bid = build_id(title, render(md_text, root, custom))
        print(f"part {k}  status={meta.get('status', '') or '-'}  build={bid}  {post.get('url', '') or '(not published)'}")
    if len(loaded) > 1:
        print(f"review ledger  {s.get('reviews', '') or '(not published: a tick shows on its own page only)'}")


def build(toml_path):
    root, s, custom, loaded, led, hub = load(toml_path)
    template = (root / s["template"]).read_text() if s.get("template") else (SKILL / "assets" / "template.html").read_text()
    # every post's build id is needed before any page is written: each page's series cards carry them
    bodies = []
    for (post, _, _, md_text), info in zip(loaded, hub):
        if led:
            led.used.clear()
        bodies.append(render(md_text, root, custom))
        if led:  # what the author reads on this page; hub.py approve --used takes this file
            info["used"] |= led.used
            info["not_ready"] = led.not_ready(info["used"])
            out = root / "numbers_used" / f"{post['out']}.json"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps({n: led.display(n) for n in sorted(info["used"])}, indent=1) + "\n")
    parts = [(t, p.get("url", ""), m.get("status", ""), m.get("experiments", ""), build_id(t, b))
             for (p, m, t, _), b in zip(loaded, bodies)]
    ledger = s.get("reviews", "")
    ok = True
    for k, (post, meta, title, md_text) in enumerate(loaded, 1):
        body = bodies[k - 1]
        bid = parts[k - 1][4]
        name = s.get("name", "")
        series_line = "" if not name or name.strip() == title.strip() else \
            f'<p class="series-line">Part of the series: {html.escape(name)}</p>'
        banner = ""
        if meta.get("status") == "unfinished":
            banner = ('<div class="banner"><span class="tag preliminary">unfinished</span> '
                      "This part describes work in progress; the results below are preliminary.</div>")
        elif meta.get("status") == "finished":
            # set when the author approves the post (SKILL.md step 6); the label turns green
            banner = ('<div class="banner done"><span class="tag positive">finished</span> '
                      "This part is complete and has been reviewed by the author.</div>")
        built = meta.get("date") or date.today().isoformat()
        try:
            built = date.fromisoformat(built).strftime("%-d %b %Y")
        except ValueError:
            pass
        meta_bits = [f'<span class="kind">{html.escape(s.get("kind", "Research diary"))}</span>']
        if len(loaded) > 1:
            meta_bits.append(f"<span>Part {k} of {len(loaded)}</span>")
        if exp_label(meta.get("experiments")):
            meta_bits.append(f"<span>{exp_label(meta.get('experiments'))}</span>")
        meta_bits.append(f"<span>{built}</span>")
        tick = review_box(meta.get("status"), bid)
        if "{{REVIEW}}" not in template:  # a series template written before the tick: keep it under the banner
            banner, tick = banner + "\n" + tick, ""
        page = (template.replace("{{TITLE}}", html.escape(title))
                .replace("{{META}}", "".join(meta_bits))
                .replace("{{SERIESLINE}}", series_line if len(loaded) > 1 else "")
                .replace("{{BANNER}}", banner)
                .replace("{{REVIEW}}", tick)
                .replace("{{TOC}}", toc(body))
                .replace("{{BODY}}", body)
                .replace("{{SERIESNAV}}", series_nav(parts, k, ledger))
                .replace("{{FOOTER}}", s.get("footer", "")))
        out = root / "site" / post["out"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page)
        print(f"wrote {out.relative_to(root)} ({len(page) // 1024} KB, build {bid})")
        ok &= check(page, post["source"], root, meta.get("experiments", ""), meta.get("status", ""), md_text,
                    hub[k - 1]["problems"], hub[k - 1].get("not_ready", ()))
    if len(loaded) > 1:
        out = root / "site" / "reviews" / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(review_ledger(s.get("name", "")))
        print(f"wrote {out.relative_to(root)} (the series' review ledger)")
        if not ledger and any(p[2] == "unfinished" for p in parts):
            # once two posts are live, a missing ledger is a fault the author sees: the tick stays on its page
            live = sum(1 for p in parts if p[1]) > 1
            ok &= not live
            print(f"  {'CHECK' if live else 'NOTE'} no review ledger link in blog.toml ([series] reviews = \"…\"): a "
                  "review tick shows on its own page only. Publish site/reviews/index.html once (publishing.md, "
                  "\"The review ledger\").")
        # one edited post changes every page: the cards carry its build id, which its tick is compared with
        print("republish: every post of the series, not only the one that was edited")
    return ok


POST_SKELETON = """---
part: {n}
status: draft          # "unfinished": amber work-in-progress label; "finished": green label, set on the author's approval
date: {today}          # shown in the meta line above the title
experiments:           # the experiment numbers this part reports, e.g. E004, E005; "none" if it reports no run
---

# Part {n}: the question this post answers

Working notes (not published): everything between the title and the first `##` heading.

## Important notes for generating the blog HTML

<!-- Requests for the next build go here. This section is never published. -->

## 0. Motivation

Why this question, in a few paragraphs. No date in this heading.

## 1. First thing tried (6–7 Sep 2026)

Why this step was taken.

**Question.** What this section sets out to find, as one plain question.

**Dataset.** What the data was: source, size, split.

**Model.** Which model, and what was set on it. (**Model and training.** when something was trained.)

**Evaluation.** How it was scored: what is compared, the measure and what its values mean. No results here.

<!-- Then the figure, if the section has one, with a caption of one short, plain sentence and no result numbers. No result text here: the build flags any
paragraph after the setting. Results go in the closing below. No tables. See AUTHOR_GUIDE.md. -->

## What the results say, in plain words

**The question, in a few words?** The answer first, then what it is compared with. Two or three sentences per question. This is the post's only result section. Each question has at most three result numbers, each as a result macro.

## References
"""


def init(target, series, parts):
    target = Path(target)
    target.mkdir(parents=True, exist_ok=True)
    (target / "fig").mkdir(exist_ok=True)
    today = date.today().isoformat()
    posts = []
    for n in range(1, parts + 1):
        src = target / f"part{n}.md"
        if not src.exists():
            src.write_text(POST_SKELETON.format(n=n, today=today))
        posts.append(f'[[posts]]\nsource = "part{n}.md"\nout = "part{n}"\nurl = ""\n')
    cfg = target / "blog.toml"
    if not cfg.exists():
        cfg.write_text(
            f'[series]\nname = "{series}"\nkind = "Research diary"\nfigures = "fig"\n'
            'reviews = ""  # link of the series\' review ledger, after its first publish (site/reviews/index.html)\n'
            'hub = ""      # the results hub, e.g. "../hub/build/numbers.json"; result numbers then come from it by name\n'
            'footer = ""   # e.g. \'Code: <a href="https://github.com/org/repo">github.com/org/repo</a>\'\n\n'
            + "\n".join(posts))
    shutil.copy(SKILL / "assets" / "AUTHOR_GUIDE.md", target / "AUTHOR_GUIDE.md")
    print(f"scaffolded {target}: blog.toml, {parts} post files, fig/, AUTHOR_GUIDE.md")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "init":
        ap = argparse.ArgumentParser()
        ap.add_argument("cmd")
        ap.add_argument("dir")
        ap.add_argument("--series", required=True)
        ap.add_argument("--parts", type=int, default=1)
        a = ap.parse_args()
        init(a.dir, a.series, a.parts)
    elif len(sys.argv) == 3 and sys.argv[1] == "review":
        review(sys.argv[2])
    elif len(sys.argv) == 2:
        sys.exit(0 if build(sys.argv[1]) else 1)
    else:
        print(__doc__)
        sys.exit(2)
