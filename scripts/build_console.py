"""Draws the profile README as one console window made of stacked SVG slices.

GitHub strips scripts and styles from a README but shows SVG images, and an SVG keeps its own CSS and SMIL
animations. Each slice draws only its part of the frame (the top edge in the header, the side rails in the
middle, the bottom edge in the footer), so stacked together they read as a single window.
"""

import base64
import html
import io
import math
import os
import random
import re
import textwrap
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

from activity import Activity, fetch_activity
from upstream import USER, Upstream, fetch_upstream

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "console"
FONTS = ROOT / "fonts"

W = 880
LEFT, RIGHT = 16, 864
CHAR = 0.6  # JetBrains Mono advance width, in em
STATIC = os.environ.get("STATIC") == "1"

BG = "#0b0c16"
VIOLET, PINK, MINT = "#a78bfa", "#f472b6", "#86efac"
FG, DIM, FAINT, STRONG = "#c9c6e8", "#8b8fb3", "#565a7c", "#f4f1ff"
LINE = "rgba(167,139,250,.14)"

EMAIL = "prakashsamanta365@gmail.com"
NOTES = "https://github.com/prakashsam25/commerce-frontiers/blob/main/posts"

LINKS = [
    ("portfolio", "https://prakashsam25.github.io"),
    ("research", "https://github.com/prakashsam25/commerce-frontiers"),
    ("experiments", "https://github.com/prakashsam25/commerce-frontiers-lab"),
    ("email", f"mailto:{EMAIL}"),
]

ABOUT = (
    "I'm a technical lead and AI developer. I work directly with customers and their teams: sitting in on "
    "discovery, finding the problem worth solving, and turning it into a working prototype on their own data "
    "in days rather than months. Then I take it the rest of the way, wiring it into their systems, hardening it "
    "for production and staying close after launch, so what we learn in the field flows back into the product. "
    "Lately I have been writing about a stranger question: what changes when the buyer is an agent too?"
)

DUTIES = [
    ("Discover", "sit with customers, map the workflow, agree what success looks like"),
    ("Prototype", "a working demo on real data in days, not a slide deck"),
    ("Integrate", "connect models to customer data, APIs, auth and existing systems"),
    ("Deploy", "ship into their cloud or on-prem, with evals, monitoring and guardrails"),
    ("Own it", "stay through rollout, train the people using it, measure the impact"),
    ("Feed back", "turn field lessons into product features and reusable tooling"),
    ("Lead", "guide the engineers building it and explain trade-offs to every audience"),
]

PRINCIPLES = [
    ("Reproduce it before fixing it", "Every fix starts as a failing test, so the bug cannot quietly come back."),
    ("Put the rules in code", "Budgets, permissions and limits live in testable code around the model, not in a prompt."),
    ("Keep changes small", "Narrow pull requests a reviewer can approve in one sitting, and the same bar for my team."),
    ("Measure before shipping", "A new version ships only when it beats the current one on the same evaluation."),
]

RESEARCH = [
    ("When your shopping agent haggles with the store's agent", "01-agent-to-agent-negotiation.md",
     "The buyer agent revealed its full budget in every negotiation"),
    ("The website that builds itself for every shopper", "02-generated-storefronts.md",
     "Generated pages won most comparisons, but the judge was too biased to trust"),
    ("Know your agent: trust when the buyer is a machine", "03-know-your-agent.md",
     "A mandate checker blocked every rule break, yet manipulated listings got through"),
    ("Buying before you ask", "04-proactive-shopping.md",
     "Auto-ordering works only for the most regular items"),
    ("AI hosts that sell around the clock", "05-ai-live-stream-sellers.md",
     "Fast, mostly correct answers, and one confident out-of-stock mistake"),
    ("Predicting demand for products that don't exist yet", "06-demand-for-products-that-do-not-exist.md",
     "Synthetic shoppers passed sanity checks but hardly disagreed with each other"),
    ("The shopping agent that works only for you", "07-private-on-device-shopping-agents.md",
     "A private on-device agent respected constraints far better than a store assistant"),
]

TOOLBOX = [
    ("delivery", ["discovery", "prototyping", "integrations", "rollout"]),
    ("languages", ["Python", "TypeScript", "SQL"]),
    ("backend", ["APIs", "services", "databases", "system design"]),
    ("ai", ["LLM APIs", "LangGraph", "MCP", "retrieval", "PyTorch", "vLLM"]),
    ("reliability", ["testing", "evals", "Langfuse", "guardrails"]),
]

TITLES = {
    "OWASP/legacy2mcp": "IBM Db2 LUW, Firebird and SAP SQL Anywhere dialects",
    "sillsdev/appbuilder-pwa": "Polyfill Array.toSorted for older Safari",
    "huggingface/controlnet_aux": "Compatibility with the MediaPipe Tasks API",
    "Aspian-Alliance/agent-rulebook": "Deterministic Cline rules target",
}

CSS = f"""
text{{font-family:'JBM',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
.fg{{fill:{FG}}}.dim{{fill:{DIM}}}.faint{{fill:{FAINT}}}.st{{fill:{STRONG}}}.vi{{fill:{VIOLET}}}.pk{{fill:{PINK}}}.mi{{fill:{MINT}}}
.b{{font-weight:700}}
@keyframes fade{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
.ln{{animation:fade .55s ease-out both}}
@keyframes blink{{50%{{opacity:0}}}}
.cur{{animation:blink 1.1s step-end infinite}}
@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.3}}}}
.pulse{{animation:pulse 2.6s ease-in-out infinite}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""

_font_cache: dict[tuple[int, str], str] = {}


def font_face(weight: int, chars: str) -> str:
    key = (weight, chars)
    if key not in _font_cache:
        font = TTFont(FONTS / f"jetbrains-mono-latin-{weight}-normal.woff2")
        options = subset.Options()
        options.flavor = "woff2"
        options.layout_features = []
        options.name_IDs = []
        subsetter = subset.Subsetter(options)
        subsetter.populate(text=chars)
        subsetter.subset(font)
        buffer = io.BytesIO()
        font.save(buffer)
        data = base64.b64encode(buffer.getvalue()).decode()
        _font_cache[key] = (
            f"@font-face{{font-family:'JBM';font-weight:{weight};"
            f"src:url(data:font/woff2;base64,{data}) format('woff2')}}"
        )
    return _font_cache[key]


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def fit(text: str, size: float, width: float) -> str:
    limit = int(width / (size * CHAR))
    return text if len(text) <= limit else text[: max(limit - 1, 1)].rstrip() + "…"


def compact(n: int) -> str:
    return f"{n / 1000:.1f}".rstrip("0").rstrip(".") + "k" if n >= 1000 else str(n)


def text(x, y, content, cls="fg", size=14, anchor="start", delay=None, extra=""):
    animated = f' style="animation-delay:{delay:.2f}s"' if delay is not None else ""
    classes = f"{cls} ln" if delay is not None else cls
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" class="{classes}" font-size="{size}" text-anchor="{anchor}"'
        f"{animated} {extra}>{content}</text>"
    )


def prompt(x, y, command, delay=0.0, path="~"):
    return text(
        x, y,
        f'<tspan class="vi">{esc(path)}</tspan><tspan class="pk"> $ </tspan><tspan class="st">{esc(command)}</tspan>',
        size=14, delay=delay,
    )


def frame(w: int, h: int, x0: int, top: bool, bottom: bool) -> tuple[str, str]:
    l, r = LEFT - x0, RIGHT - x0
    radius = 14
    y0 = 0 if top else -20
    y1 = h - 14 if bottom else h + 20
    shape = f'x="{l}" y="{y0}" width="{r - l}" height="{y1 - y0}" rx="{radius if top or bottom else 0}"'
    background = f'<rect {shape} fill="{BG}"/><rect {shape} fill="url(#grid)"/>'

    if top:
        outline = f"M{l} {h + 40}V{radius}A{radius} {radius} 0 0 1 {l + radius} 0H{r - radius}A{radius} {radius} 0 0 1 {r} {radius}V{h + 40}"
    elif bottom:
        outline = f"M{l} -40V{y1 - radius}A{radius} {radius} 0 0 0 {l + radius} {y1}H{r - radius}A{radius} {radius} 0 0 0 {r} {y1 - radius}V-40"
    else:
        outline = f"M{l} -40V{h + 40}M{r} -40V{h + 40}"
    rails = (
        f'<path d="{outline}" fill="none" stroke="url(#rail)" stroke-width="4" opacity=".55" filter="url(#glow)"/>'
        f'<path d="{outline}" fill="none" stroke="url(#rail)" stroke-width="1.4"/>'
    )
    return background, rails


def write_svg(name: str, h: int, body: str, label: str, *, w: int = W, x0: int = 0,
              top: bool = False, bottom: bool = False, css: str = "", defs: str = "") -> None:
    visible = html.unescape(re.sub(r"<[^>]+>", "", body))
    chars = "".join(sorted(set(visible + " ")))
    l, r = LEFT - x0, RIGHT - x0
    background, rails = frame(w, h, x0, top, bottom)
    if STATIC:
        css += "*{animation:none!important}"
    doc = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{esc(label)}">'
        f"<style>{font_face(400, chars)}{font_face(700, chars)}{CSS}{css}</style>"
        "<defs>"
        f'<pattern id="grid" x="{-x0}" width="40" height="40" patternUnits="userSpaceOnUse">'
        f'<path d="M40 0H0V40" fill="none" stroke="{VIOLET}" stroke-opacity=".055"/></pattern>'
        f'<linearGradient id="rail" gradientUnits="userSpaceOnUse" x1="{l}" y1="0" x2="{r}" y2="0">'
        f'<stop offset="0" stop-color="{VIOLET}"/><stop offset="1" stop-color="{PINK}"/></linearGradient>'
        f'<filter id="glow" filterUnits="userSpaceOnUse" x="-60" y="-80" width="{w + 120}" height="{h + 160}">'
        '<feGaussianBlur stdDeviation="5"/></filter>'
        '<filter id="soft" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="5"/></filter>'
        f"{defs}</defs>"
        f"{background}{body}{rails}</svg>\n"
    )
    (OUT / name).write_text(doc)


def height_for(content: float) -> int:
    return int(math.ceil(content / 40) * 40)


# Slices


def header() -> None:
    h = 360
    l = LEFT
    dots = "".join(
        f'<circle cx="{l + 24 + i * 18}" cy="20" r="5.5" fill="{c}"/>'
        for i, c in enumerate([PINK, VIOLET, FAINT])
    )
    command = "whoami"
    step = 14 * CHAR
    typed_x = l + 36 + len("~ $ ") * step
    values = ";".join(f"{i * step:.1f}" for i in range(len(command) + 1))
    orbit_cx, orbit_cy = 712, 196
    orbit = (
        f'<circle cx="{orbit_cx}" cy="{orbit_cy}" r="60" fill="url(#halo)"/>'
        f'<circle cx="{orbit_cx}" cy="{orbit_cy}" r="38" fill="none" stroke="{VIOLET}" stroke-opacity=".35"/>'
        f'<g><circle cx="{orbit_cx}" cy="{orbit_cy}" r="74" fill="none" stroke="{VIOLET}" stroke-opacity=".3" stroke-dasharray="3 7"/>'
        f'<circle cx="{orbit_cx + 74}" cy="{orbit_cy}" r="5" fill="{PINK}"/>'
        f'<animateTransform attributeName="transform" type="rotate" from="0 {orbit_cx} {orbit_cy}" to="360 {orbit_cx} {orbit_cy}" dur="24s" repeatCount="indefinite"/></g>'
        f'<g><circle cx="{orbit_cx}" cy="{orbit_cy}" r="112" fill="none" stroke="{PINK}" stroke-opacity=".16"/>'
        f'<circle cx="{orbit_cx}" cy="{orbit_cy - 112}" r="4" fill="{VIOLET}"/>'
        f'<circle cx="{orbit_cx - 79}" cy="{orbit_cy + 79}" r="2.5" fill="{MINT}"/>'
        f'<animateTransform attributeName="transform" type="rotate" from="360 {orbit_cx} {orbit_cy}" to="0 {orbit_cx} {orbit_cy}" dur="60s" repeatCount="indefinite"/></g>'
        f'<circle cx="{orbit_cx}" cy="{orbit_cy}" r="7" fill="{PINK}" class="pulse"/>'
    )
    body = (
        dots
        + text(W / 2, 25, "prakash@github: ~", "faint", 12, "middle")
        + f'<path d="M{l} 40H{RIGHT}" stroke="{LINE}"/>'
        + orbit
        + text(l + 36, 88, '<tspan class="vi">~</tspan><tspan class="pk"> $ </tspan>', size=14)
        + f'<clipPath id="typing"><rect x="{typed_x}" y="70" width="{len(command) * step}" height="24">'
        f'<animate attributeName="width" values="{values}" dur="0.9s" begin="0.2s" fill="freeze" calcMode="discrete"/>'
        "</rect></clipPath>"
        + f'<g clip-path="url(#typing)">{text(typed_x, 88, command, "st", 14)}</g>'
        + f'<text x="{l + 34}" y="156" font-size="54" class="b" fill="{VIOLET}" opacity=".55" filter="url(#soft)">Prakash Samanta</text>'
        + f'<text x="{l + 34}" y="156" font-size="54" class="b ln" fill="url(#name)" style="animation-delay:1.1s">Prakash Samanta</text>'
        + text(l + 36, 198, "Technical Lead · AI Developer", "st", 20, delay=1.4)
        + text(l + 36, 230, "customer-facing AI · backend systems · team leadership", "dim", 14, delay=1.6)
        + text(l + 36, 278, "# I work alongside customers to turn real, messy problems", "faint", 13, delay=1.8)
        + text(l + 36, 300, "# into AI systems that ship and keep working in their world.", "faint", 13, delay=1.9)
        + text(l + 36, 340, '<tspan class="vi">~</tspan><tspan class="pk"> $ </tspan>', size=14)
        + f'<rect x="{l + 36 + 4 * step}" y="327" width="{step}" height="17" fill="{VIOLET}" class="cur"/>'
    )
    defs = (
        f'<linearGradient id="name" x1="0" x2="1"><stop offset="0" stop-color="{STRONG}"/>'
        f'<stop offset=".55" stop-color="{VIOLET}"/><stop offset="1" stop-color="{PINK}"/></linearGradient>'
        f'<radialGradient id="halo"><stop offset="0" stop-color="{PINK}" stop-opacity=".35"/>'
        f'<stop offset="1" stop-color="{PINK}" stop-opacity="0"/></radialGradient>'
    )
    write_svg("header.svg", h, body, "Prakash Samanta, Technical Lead and AI Developer. Customer-facing AI, backend systems, team leadership.", top=True, defs=defs)


def chip_slices() -> list[tuple[int, int, float, float]]:
    """Slice bounds and chip bounds, in window coordinates, so every chip sits wholly inside its own image."""
    gap = 12
    chip = (RIGHT - LEFT - 40 - gap * (len(LINKS) - 1)) / len(LINKS)
    starts = [LEFT + 20 + i * (chip + gap) for i in range(len(LINKS))]
    bounds = [0] + [round(s + chip + gap / 2) for s in starts[:-1]] + [W]
    return [(bounds[i], bounds[i + 1], starts[i], starts[i] + chip) for i in range(len(LINKS))]


def link_chips() -> None:
    for (label, _), (x0, x1, c0, c1) in zip(LINKS, chip_slices()):
        w = x1 - x0
        cx0, cx1 = c0 - x0, c1 - x0
        body = (
            f'<rect x="{cx0:.1f}" y="14" width="{cx1 - cx0:.1f}" height="48" rx="10" fill="rgba(167,139,250,.06)" stroke="rgba(167,139,250,.28)"/>'
            + text((cx0 + cx1) / 2, 43, f'{esc(label)}<tspan class="pk"> ›</tspan>', "st", 14, "middle")
        )
        write_svg(f"link-{label}.svg", 80, body, label.capitalize(), w=w, x0=x0)


def section(name: str, title: str, comment: str) -> None:
    l = LEFT
    body = (
        f'<text x="{l + 36}" y="40" font-size="20" class="b" fill="{VIOLET}" opacity=".7" filter="url(#soft)">{esc(title)}</text>'
        + text(l + 36, 40, f'<tspan class="vi">{esc(title)}</tspan>', size=20, extra='font-weight="700"')
        + f'<rect x="{l + 36 + len(title) * 20 * CHAR + 6}" y="25" width="10" height="19" fill="{PINK}" class="cur"/>'
        + text(l + 36, 66, esc(comment), "faint", 12.5)
    )
    write_svg(f"section-{name}.svg", 80, body, title)


def about() -> None:
    lines = textwrap.wrap(ABOUT, 90)
    l = LEFT
    body = prompt(l + 36, 32, "cat about.md")
    for i, line in enumerate(lines):
        body += text(l + 36, 64 + i * 24, esc(line), "fg", 14, delay=0.15 + i * 0.08)
    h = height_for(64 + len(lines) * 24 + 4)
    write_svg("about.svg", h, body, ABOUT)


def duties() -> None:
    l = LEFT
    body = prompt(l + 36, 32, "cat what-i-do.md")
    for i, (verb, desc) in enumerate(DUTIES):
        y = 66 + i * 30
        body += text(
            l + 36, y,
            f'<tspan class="pk">›</tspan><tspan class="st" font-weight="700" x="{l + 54}">{esc(verb)}</tspan>'
            f'<tspan class="dim" x="{l + 54 + 11 * 13.5 * CHAR:.1f}">{esc(desc)}</tspan>',
            size=13.5, delay=0.15 + i * 0.08,
        )
    h = height_for(66 + (len(DUTIES) - 1) * 30 + 30)
    write_svg("what-i-do.svg", h, body, "What I do: " + "; ".join(f"{v}: {d}" for v, d in DUTIES))


def principles() -> None:
    l = LEFT
    box_w, box_h, gap = 392, 112, 16
    body = prompt(l + 36, 32, "cat how-i-work.md")
    for i, (title, desc) in enumerate(PRINCIPLES):
        x = l + 24 + (i % 2) * (box_w + gap)
        y = 52 + (i // 2) * (box_h + gap)
        wrapped = textwrap.wrap(desc, int((box_w - 40) / (12.5 * CHAR)))
        body += (
            f'<g class="ln" style="animation-delay:{0.2 + i * 0.12:.2f}s">'
            f'<rect x="{x}" y="{y}" width="{box_w}" height="{box_h}" rx="12" fill="rgba(255,255,255,.02)" stroke="{LINE}"/>'
            f'<rect x="{x}" y="{y + 14}" width="2" height="{box_h - 28}" fill="url(#rail)"/>'
            + text(x + 20, y + 28, f"0{i + 1}", "pk", 12)
            + text(x + 48, y + 28, esc(title), "st", 14, extra='font-weight="700"')
            + "".join(text(x + 20, y + 56 + j * 19, esc(line), "dim", 12.5) for j, line in enumerate(wrapped[:3]))
            + "</g>"
        )
    h = height_for(52 + 2 * box_h + gap + 20)
    write_svg("how-i-work.svg", h, body, "How I work: " + "; ".join(f"{t}. {d}" for t, d in PRINCIPLES))


HEAT = ["rgba(167,139,250,.08)", "#3b2d6b", "#6d4fc4", "#a78bfa", PINK]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def count_up(x, y, value: int, size: float, start: float, fill: str, anchor="start") -> str:
    """Numbers count up from zero: each frame is its own text, shown for a moment, and the last one stays."""
    frames, step = 16, 0.055
    out = ""
    for k in range(frames - 1):
        shown = round(value * (1 - (1 - k / (frames - 1)) ** 3))
        out += (
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="700" text-anchor="{anchor}" fill="{fill}" '
            f'opacity="0" style="animation:cf {step}s linear {start + k * step:.3f}s">{shown:,}</text>'
        )
    out += (
        f'<text x="{x}" y="{y}" font-size="{size}" font-weight="700" text-anchor="{anchor}" fill="{fill}" '
        f'class="ln" style="animation-delay:{start + (frames - 1) * step:.3f}s">{value:,}</text>'
    )
    return out


def activity_tiles(a: Activity) -> None:
    current, longest = a.streaks()
    busiest = a.busiest
    tiles = [
        (a.total, "contributions", "in the last 12 months"),
        (a.active_days, "active days", f"{round(a.active_days * 100 / max(len(a.days), 1))}% of the year"),
        (longest, "longest streak", f"current streak {current} day{'s' if current != 1 else ''}"),
        (busiest.count, "busiest day", busiest.date.strftime("%d %b %Y").lstrip("0")),
    ]
    gap = 12
    tile_w = (RIGHT - LEFT - 48 - gap * 3) / 4
    body = ""
    for i, (value, label, note) in enumerate(tiles):
        x = LEFT + 24 + i * (tile_w + gap)
        body += (
            f'<g class="ln" style="animation-delay:{0.1 + i * 0.08:.2f}s">'
            f'<rect x="{x:.1f}" y="10" width="{tile_w:.1f}" height="96" rx="12" fill="rgba(255,255,255,.02)" stroke="{LINE}"/>'
            f'<rect x="{x + 16:.1f}" y="10" width="{tile_w - 32:.1f}" height="2" fill="url(#rail)" opacity=".8"/>'
            + text(x + 18, 36, esc(label), "dim", 12)
            + text(x + 18, 92, esc(note), "faint", 11)
            + "</g>"
            + count_up(round(x + 18, 1), 72, value, 28, 0.35 + i * 0.12, "url(#name)")
        )
    defs = (
        f'<linearGradient id="name" x1="0" x2="1"><stop offset="0" stop-color="{STRONG}"/>'
        f'<stop offset="1" stop-color="{VIOLET}"/></linearGradient>'
    )
    css = "@keyframes cf{from,to{opacity:1}}"
    alt = "; ".join(f"{label}: {value:,} ({note})" for value, label, note in tiles)
    write_svg("activity-tiles.svg", 120, body, alt, css=css, defs=defs)


def heatmap(a: Activity) -> None:
    cell, gap = 10.5, 3.5
    pitch = cell + gap
    weeks = a.weeks
    x0 = LEFT + 24 + 34
    grid_w = len(weeks) * pitch - gap
    x0 += (RIGHT - LEFT - 48 - 34 - grid_w) / 2
    y0 = 46
    body = ""
    seen_month = None
    for wi, week in enumerate(weeks):
        first = week[0].date
        if first.month != seen_month and first.day <= 7:
            seen_month = first.month
            if wi < len(weeks) - 2:
                body += text(x0 + wi * pitch, y0 - 10, MONTHS[first.month - 1], "faint", 11)
        cells = ""
        for d in week:
            cells += (
                f'<rect x="{x0 + wi * pitch:.1f}" y="{y0 + d.weekday * pitch:.1f}" width="{cell}" height="{cell}" rx="2.5" '
                f'fill="{HEAT[d.level]}"/>'
            )
        body += f'<g class="ln" style="animation-delay:{0.1 + wi * 0.014:.3f}s">{cells}</g>'
    for row, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        body += text(x0 - 10, y0 + row * pitch + cell - 1.5, name, "faint", 10.5, "end")
    legend_x = RIGHT - 24 - 5 * pitch - 46
    legend_y = y0 + 7 * pitch + 22
    body += text(legend_x - 8, legend_y + cell - 1.5, "less", "faint", 10.5, "end")
    body += "".join(
        f'<rect x="{legend_x + i * pitch:.1f}" y="{legend_y}" width="{cell}" height="{cell}" rx="2.5" fill="{c}"/>'
        for i, c in enumerate(HEAT)
    )
    body += text(legend_x + 5 * pitch + 4, legend_y + cell - 1.5, "more", "faint", 10.5)
    body += text(x0, legend_y + cell - 1.5, "private work shows as anonymous counts", "faint", 10.5)
    h = height_for(legend_y + cell + 18)
    write_svg("heatmap.svg", h, body, f"Contribution heatmap: {a.total:,} contributions over the last 12 months.")


def charts(a: Activity) -> None:
    h = 240
    gap = 16
    panel_w = (RIGHT - LEFT - 48 - gap) / 2
    lx = LEFT + 24
    rx = lx + panel_w + gap
    top, bottom = 52, 196

    by_month: dict[tuple[int, int], int] = {}
    for d in a.days:
        key = (d.date.year, d.date.month)
        by_month[key] = by_month.get(key, 0) + d.count
    months = list(by_month.items())[-12:]
    peak = max((v for _, v in months), default=1) or 1
    px0, px1 = lx + 22, lx + panel_w - 22
    stepx = (px1 - px0) / max(len(months) - 1, 1)
    points = [(px0 + i * stepx, bottom - (v / peak) * (bottom - top - 18)) for i, (_, v) in enumerate(months)]
    line = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in points)
    area = f"{line} L{points[-1][0]:.1f} {bottom} L{points[0][0]:.1f} {bottom} Z"
    length = sum(math.dist(points[i], points[i + 1]) for i in range(len(points) - 1))
    best = max(range(len(months)), key=lambda i: months[i][1])

    left = (
        f'<rect x="{lx}" y="10" width="{panel_w:.1f}" height="{h - 20}" rx="12" fill="rgba(255,255,255,.02)" stroke="{LINE}"/>'
        + text(lx + 18, 36, "contributions by month", "dim", 12)
        + "".join(
            f'<path d="M{px0} {bottom - f * (bottom - top - 18):.1f}H{px1}" stroke="{LINE}" stroke-dasharray="2 4"/>'
            for f in (0, 0.5, 1)
        )
        + f'<path d="{area}" fill="url(#area)" class="ln" style="animation-delay:.9s"/>'
        + f'<path d="{line}" fill="none" stroke="url(#rail)" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round" '
        f'stroke-dasharray="{length:.0f}" style="animation:draw 1.4s ease-out .2s both"/>'
        + "".join(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{3.6 if i == best else 2.2}" fill="{PINK if i == best else VIOLET}" '
            f'class="ln" style="animation-delay:{0.3 + i * 0.1:.2f}s"/>'
            for i, (x, y) in enumerate(points)
        )
        + text(points[best][0], points[best][1] - 10, f"{months[best][1]:,}", "pk", 11, "middle", delay=1.4)
        + "".join(
            text(x, bottom + 18, MONTHS[m - 1][0], "faint", 10.5, "middle")
            for (x, _), ((_, m), _) in zip(points, months)
        )
    )

    order = [1, 2, 3, 4, 5, 6, 0]
    totals = [sum(d.count for d in a.days if d.weekday == w) for w in order]
    tmax = max(totals) or 1
    bar_w = 26
    bx0 = rx + 30
    bstep = (panel_w - 60 - bar_w) / 6
    bars = ""
    for i, (w, v) in enumerate(zip(order, totals)):
        bh = max(2, (v / tmax) * (bottom - top - 18))
        x = bx0 + i * bstep
        top_bar = v == tmax
        bars += (
            f'<rect x="{x:.1f}" y="{bottom - bh:.1f}" width="{bar_w}" height="{bh:.1f}" rx="5" '
            f'fill="{"url(#barhot)" if top_bar else "url(#bar)"}" class="grow" style="animation-delay:{0.25 + i * 0.08:.2f}s"/>'
            + text(x + bar_w / 2, bottom - bh - 8, f"{v:,}", "pk" if top_bar else "dim", 10.5, "middle", delay=0.9 + i * 0.05)
            + text(x + bar_w / 2, bottom + 18, "MTWTFSS"[i], "faint", 10.5, "middle")
        )
    right = (
        f'<rect x="{rx:.1f}" y="10" width="{panel_w:.1f}" height="{h - 20}" rx="12" fill="rgba(255,255,255,.02)" stroke="{LINE}"/>'
        + text(rx + 18, 36, "contributions by weekday", "dim", 12)
        + bars
    )
    defs = (
        f'<linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".35"/>'
        f'<stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="bar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{VIOLET}"/>'
        f'<stop offset="1" stop-color="#4c3399"/></linearGradient>'
        f'<linearGradient id="barhot" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PINK}"/>'
        f'<stop offset="1" stop-color="#8f2f66"/></linearGradient>'
    )
    css = (
        "@keyframes draw{from{stroke-dashoffset:var(--len)}to{stroke-dashoffset:0}}"
        "@keyframes grow{from{transform:scaleY(0)}to{transform:none}}"
        ".grow{transform-box:fill-box;transform-origin:50% 100%;animation:grow .8s cubic-bezier(.2,.8,.2,1) both}"
    ).replace("var(--len)", f"{length:.0f}")
    alt = (
        "Contributions by month: " + ", ".join(f"{MONTHS[m - 1]} {v}" for (_, m), v in months)
        + ". By weekday: " + ", ".join(f"{n} {v}" for n, v in zip(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], totals))
    )
    write_svg("activity-charts.svg", h, left + right, alt, css=css, defs=defs)


def mix(a: Activity) -> None:
    parts = [
        ("private repositories", a.private, "#5b45a8"),
        ("commits", a.commits, VIOLET),
        ("pull requests", a.pull_requests, PINK),
        ("reviews", a.reviews, "#fbbf24"),
        ("issues", a.issues, MINT),
    ]
    parts = [p for p in parts if p[1] > 0]
    total = sum(v for _, v, _ in parts) or 1
    x0, x1 = LEFT + 36, RIGHT - 36
    width = x1 - x0
    minimum = 6
    widths = [max(minimum, v / total * width) for _, v, _ in parts]
    scale = (width - 2 * (len(parts) - 1)) / sum(widths)
    widths = [w * scale for w in widths]
    body = text(x0, 30, "where the work happens", "dim", 12)
    x = x0
    for i, ((label, value, color), w) in enumerate(zip(parts, widths)):
        body += (
            f'<rect x="{x:.1f}" y="44" width="{w:.1f}" height="14" rx="4" fill="{color}" class="grow-x" '
            f'style="animation-delay:{0.2 + i * 0.15:.2f}s"/>'
        )
        x += w + 2
    lx = x0
    for label, value, color in parts:
        item = f"{label} {value:,} · {value * 100 / total:.0f}%" if value * 100 / total >= 1 else f"{label} {value:,}"
        body += f'<rect x="{lx:.1f}" y="76" width="9" height="9" rx="2" fill="{color}"/>'
        body += text(lx + 15, 85, f'<tspan class="fg">{esc(label)}</tspan><tspan class="faint"> {esc(item[len(label):])}</tspan>', size=11.5)
        lx += (len(item) + 2) * 11.5 * CHAR + 22
    css = (
        "@keyframes growx{from{transform:scaleX(0)}to{transform:none}}"
        ".grow-x{transform-box:fill-box;transform-origin:0 50%;animation:growx .7s cubic-bezier(.2,.8,.2,1) both}"
    )
    write_svg("activity-mix.svg", 120, body,
              "Where the work happens: " + ", ".join(f"{label} {value}" for label, value, _ in parts), css=css)


def star(x: float, y: float, r: float = 5) -> str:
    points = " ".join(
        f"{x + (r if k % 2 == 0 else r * 0.45) * math.sin(k * math.pi / 5):.1f},"
        f"{y - (r if k % 2 == 0 else r * 0.45) * math.cos(k * math.pi / 5):.1f}"
        for k in range(10)
    )
    return f'<polygon points="{points}" fill="{FG}"/>'


def skyline(projects: list[Upstream]) -> None:
    h = 400
    ground = 318
    rng = random.Random(USER)
    by_stars = sorted(projects, key=lambda p: p.stars, reverse=True)
    order: list[Upstream] = []
    for i, p in enumerate(by_stars):
        if i % 2:
            order.insert(0, p)
        else:
            order.append(p)
    if len(order) % 2 == 0:
        order.reverse()

    sky = "".join(
        f'<circle cx="{rng.uniform(LEFT + 20, RIGHT - 20):.0f}" cy="{rng.uniform(16, 150):.0f}" r="{rng.choice([0.8, 1, 1.3])}" '
        f'fill="{STRONG}" opacity="{rng.uniform(.25, .7):.2f}"'
        + (f' class="pulse" style="animation-delay:{rng.uniform(0, 2.5):.1f}s"' if rng.random() < .35 else "")
        + "/>"
        for _ in range(46)
    )
    moon = (
        f'<circle cx="790" cy="62" r="34" fill="url(#moonglow)"/>'
        f'<circle cx="790" cy="62" r="15" fill="{STRONG}" opacity=".92"/>'
        f'<circle cx="797" cy="57" r="13" fill="{BG}"/>'
    )
    floor = (
        f'<clipPath id="floor"><rect x="{LEFT}" y="{ground - 34}" width="{RIGHT - LEFT}" height="{h - ground + 34}"/></clipPath>'
        f'<g clip-path="url(#floor)" stroke="{VIOLET}" stroke-opacity=".09">'
        + "".join(f'<path d="M{x} {ground - 34}l240 120M{x} {ground - 34}l-240 120"/>' for x in range(-200, W + 240, 40))
        + "</g>"
        f'<rect x="{LEFT}" y="{ground - 40}" width="{RIGHT - LEFT}" height="120" fill="url(#fade)"/>'
        f'<ellipse cx="{W / 2}" cy="{ground + 8}" rx="380" ry="40" fill="url(#horizon)"/>'
    )

    slot = (RIGHT - LEFT - 80) / max(len(order), 1)
    a = min(26, slot * 0.36)
    buildings = ""
    labels = ""
    for i, p in enumerate(order):
        cx = LEFT + 40 + slot * (i + 0.5)
        tall = 34 + 34 * math.log10(p.stars + 1)
        merged = p.merged > 0
        left_c, right_c, top_c = ("#7c5cd6", "#4c3399", "#d8ccff") if merged else ("#d9579b", "#8f2f66", "#fbd0e6")
        gy = ground
        left_face = f"{cx - a},{gy - a / 2} {cx},{gy} {cx},{gy - tall} {cx - a},{gy - a / 2 - tall}"
        right_face = f"{cx},{gy} {cx + a},{gy - a / 2} {cx + a},{gy - a / 2 - tall} {cx},{gy - tall}"
        top_face = f"{cx},{gy - tall} {cx + a},{gy - a / 2 - tall} {cx},{gy - a - tall} {cx - a},{gy - a / 2 - tall}"

        windows = ""
        rows = int((tall - 14) // 12)
        for row in range(rows):
            v = 10 + row * 12
            for side in (-1, 1):
                for u in (0.28, 0.66):
                    if rng.random() < 0.42:
                        continue
                    x1 = cx + side * a * u
                    y1 = gy - a / 2 * u - v
                    du = side * a * 0.18
                    lit = rng.random() < 0.7
                    color = "#fff4d6" if lit else "#1a1b2e"
                    twinkle = ' class="pulse"' if lit and rng.random() < 0.08 else ""
                    windows += (
                        f'<polygon points="{x1:.1f},{y1:.1f} {x1 + du:.1f},{y1 - abs(du) / 2:.1f} '
                        f'{x1 + du:.1f},{y1 - abs(du) / 2 - 5:.1f} {x1:.1f},{y1 - 5:.1f}" fill="{color}" '
                        f'opacity="{0.85 if lit else 0.9}"{twinkle}/>'
                    )
        antenna = ""
        if p is by_stars[0]:
            antenna = (
                f'<path d="M{cx} {gy - a - tall}v-18" stroke="{FG}" stroke-width="1.2"/>'
                f'<circle cx="{cx}" cy="{gy - a - tall - 20}" r="2.6" fill="{PINK}" class="pulse"/>'
            )
        buildings += (
            f'<g class="bld" style="animation-delay:{0.15 + i * 0.09:.2f}s">'
            f'<polygon points="{left_face}" fill="{left_c}"/>'
            f'<polygon points="{right_face}" fill="{right_c}"/>'
            f'<polygon points="{top_face}" fill="{top_c}"/>'
            f"{windows}{antenna}</g>"
        )
        name = p.repo.split("/")[1]
        label_y = ground + 26 + (i % 2) * 16
        labels += text(cx, label_y, esc(fit(name, 11, slot * 1.9)), "dim", 11, "middle", delay=0.9 + i * 0.05)
        if p.stars:
            top_y = gy - a - tall - (30 if antenna else 10)
            labels += (
                f'<g class="ln" style="animation-delay:{1.0 + i * 0.05:.2f}s">'
                + star(cx - len(compact(p.stars)) * 3.3 - 6, top_y - 4, 4.5)
                + text(cx + 4, top_y, compact(p.stars), "fg", 11, "middle")
                + "</g>"
            )

    legend = (
        f'<rect x="{RIGHT - 220}" y="{h - 26}" width="9" height="9" fill="#7c5cd6"/>'
        + text(RIGHT - 206, h - 18, "merged", "dim", 11)
        + f'<rect x="{RIGHT - 136}" y="{h - 26}" width="9" height="9" fill="#d9579b"/>'
        + text(RIGHT - 122, h - 18, "in review", "dim", 11)
        + text(LEFT + 36, h - 18, "height = project stars", "faint", 11)
    )
    defs = (
        f'<radialGradient id="moonglow"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".35"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="horizon"><stop offset="0" stop-color="{PINK}" stop-opacity=".18"/><stop offset="1" stop-color="{PINK}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}" stop-opacity=".9"/><stop offset=".5" stop-color="{BG}" stop-opacity="0"/></linearGradient>'
    )
    css = (
        "@keyframes rise{from{transform:scaleY(0)}to{transform:none}}"
        ".bld{transform-box:fill-box;transform-origin:50% 100%;animation:rise 1s cubic-bezier(.2,.8,.2,1) both}"
    )
    alt = "Open source skyline: one building per project, height by stars. " + "; ".join(
        f"{p.repo} ({p.stars} stars, {'merged' if p.merged else 'in review'})" for p in by_stars
    )
    write_svg("skyline.svg", h, sky + moon + floor + buildings + labels + legend, alt, css=css, defs=defs)


def status_label(p: Upstream) -> tuple[str, str]:
    if p.merged:
        return ("merged" if p.merged == 1 else f"{p.merged} merged"), VIOLET
    return ("in review" if p.open == 1 else f"{p.open} in review"), MINT


def oss_rows(projects: list[Upstream]) -> list[tuple[str, str, str]]:
    rows = []
    l, r = LEFT, RIGHT
    for i, p in enumerate(projects):
        owner, name = p.repo.split("/")
        label, color = status_label(p)
        title = TITLES.get(p.repo, p.titles[0])
        pill_w = len(label) * 11 * CHAR + 20
        repo_text = fit(f"{owner}/{name}", 13, 270)
        owner_part, _, name_part = repo_text.partition("/")
        body = (
            f'<circle cx="{l + 40}" cy="21" r="4" fill="{color}"/>'
            + text(l + 56, 25, f'<tspan class="faint">{esc(owner_part)}/</tspan><tspan class="st" font-weight="700">{esc(name_part)}</tspan>', size=13)
            + text(l + 340, 25, esc(fit(title, 13, r - pill_w - 40 - (l + 340))), "dim", 13)
            + f'<rect x="{r - 28 - pill_w}" y="10" width="{pill_w}" height="21" rx="10.5" fill="none" stroke="{color}" stroke-opacity=".5"/>'
            + text(r - 28 - pill_w / 2, 24.5, label, "", 11, "middle", extra=f'fill="{color}"')
            + f'<path d="M{l + 24} 39.5H{r - 24}" stroke="{LINE}"/>'
        )
        file = f"oss-{i + 1:02d}.svg"
        write_svg(file, 40, body, f"{p.repo}: {title} ({label})")
        rows.append((file, p.url, f"{p.repo}: {title} ({label})"))
    return rows


def wide_button(name: str, label: str) -> None:
    l, r = LEFT, RIGHT
    body = (
        f'<rect x="{l + 24}" y="16" width="{r - l - 48}" height="40" rx="10" fill="rgba(167,139,250,.06)" stroke="rgba(167,139,250,.28)"/>'
        + text(W / 2, 41, f'{esc(label)}<tspan class="pk"> ›</tspan>', "st", 13, "middle")
    )
    write_svg(name, 80, body, label)


def research_rows() -> list[tuple[str, str, str]]:
    rows = []
    l, r = LEFT, RIGHT
    for i, (title, file, finding) in enumerate(RESEARCH):
        body = (
            text(l + 36, 32, f"{i + 1:02d}", "pk", 13)
            + text(l + 76, 32, esc(fit(title, 14, r - l - 120)), "st", 14, extra='font-weight="700"')
            + text(l + 76, 56, esc(fit(finding, 12.5, r - l - 120)), "dim", 12.5)
            + f'<path d="M{l + 24} 79.5H{r - 24}" stroke="{LINE}"/>'
        )
        name = f"research-{i + 1:02d}.svg"
        write_svg(name, 80, body, f"{title}. Finding: {finding}")
        rows.append((name, f"{NOTES}/{file}", f"{title}. Finding: {finding}"))
    return rows


def toolbox() -> None:
    l = LEFT
    body = prompt(l + 36, 32, "ls toolbox/")
    for i, (group, items) in enumerate(TOOLBOX):
        y = 56 + i * 40
        body += text(l + 36, y + 19, f"{group}/", "vi", 13, delay=0.15 + i * 0.1)
        x = l + 170
        chips = ""
        for item in items:
            cw = len(item) * 12 * CHAR + 22
            chips += (
                f'<rect x="{x}" y="{y + 2}" width="{cw}" height="26" rx="13" fill="rgba(167,139,250,.07)" stroke="{LINE}"/>'
                + text(x + cw / 2, y + 19.5, esc(item), "fg", 12, "middle")
            )
            x += cw + 8
        body += f'<g class="ln" style="animation-delay:{0.2 + i * 0.1:.2f}s">{chips}</g>'
    write_svg("toolbox.svg", height_for(56 + len(TOOLBOX) * 40 + 8), body,
              "Toolbox. " + ". ".join(f"{g}: {', '.join(items)}" for g, items in TOOLBOX))


def footer() -> None:
    l = LEFT
    body = (
        prompt(l + 36, 32, "exit")
        + f'<circle cx="{l + 42}" cy="61" r="4" fill="{MINT}" class="pulse"/>'
        + text(l + 54, 65, f'<tspan class="mi">open to new roles</tspan><tspan class="faint">  ·  say hello at </tspan><tspan class="st">{EMAIL}</tspan>', size=13)
        + text(RIGHT - 36, 65, "connection closed.", "faint", 12, "end")
    )
    write_svg("footer.svg", 120, body, f"Open to new roles. Say hello at {EMAIL}.", bottom=True)


def img(file: str, alt: str, width: str = "100%") -> str:
    return f'<img src="./assets/console/{file}" width="{width}" align="top" alt="{esc(alt)}">'


def build_readme(oss: list[tuple[str, str, str]], research: list[tuple[str, str, str]]) -> str:
    chips = "".join(
        f'<a href="{url}">{img(f"link-{label}.svg", label.capitalize(), f"{(x1 - x0) * 100 / W - 0.0001:.4f}%")}</a>'
        for (label, url), (x0, x1, _, _) in zip(LINKS, chip_slices())
    )
    lines = [
        '<p align="center">',
        img("header.svg", "Prakash Samanta, Technical Lead and AI Developer. Customer-facing AI, backend systems, team leadership."),
        chips,
        img("about.svg", ABOUT),
        img("what-i-do.svg", "What I do: " + "; ".join(f"{v}: {d}" for v, d in DUTIES)),
        img("how-i-work.svg", "How I work"),
        img("section-activity.svg", "Activity"),
        img("activity-tiles.svg", "Activity in the last 12 months"),
        img("heatmap.svg", "Contribution heatmap"),
        img("activity-charts.svg", "Contributions by month and by weekday"),
        img("activity-mix.svg", "Where the work happens"),
        img("section-oss.svg", "Open source"),
        img("skyline.svg", "Open source skyline: one building per project, height by stars"),
        *(f'<a href="{url}">{img(file, alt)}</a>' for file, url, alt in oss),
        f'<a href="https://github.com/pulls?q=author%3A{USER}+is%3Apr+-user%3A{USER}">{img("all-prs.svg", "All pull requests on GitHub")}</a>',
        img("section-research.svg", "Research notes"),
        *(f'<a href="{url}">{img(file, alt)}</a>' for file, url, alt in research),
        f'<a href="https://github.com/prakashsam25/commerce-frontiers-lab">{img("all-experiments.svg", "Experiments and results")}</a>',
        img("toolbox.svg", "Toolbox"),
        f'<a href="mailto:{EMAIL}">{img("footer.svg", "Open to new roles. Say hello by email.")}</a>',
        "</p>",
        "",
        "<!-- Generated by scripts/build_console.py. Edit the script, not this file. -->",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()
    projects = fetch_upstream(with_meta=True)[:10]

    header()
    link_chips()
    about()
    duties()
    principles()
    activity = fetch_activity()
    section("activity", "~/activity", "# twelve months of commits, reviews and pull requests, redrawn daily")
    activity_tiles(activity)
    heatmap(activity)
    charts(activity)
    mix(activity)
    section("oss", "~/open-source", "# fixes and features sent to other people's projects, redrawn daily")
    skyline(projects)
    oss = oss_rows(projects)
    wide_button("all-prs.svg", "all pull requests on GitHub")
    section("research", "~/research", "# working notes on commerce when the buyer is an agent too")
    research = research_rows()
    wide_button("all-experiments.svg", "experiments and results")
    toolbox()
    footer()

    (ROOT / "README.md").write_text(build_readme(oss, research))
    print(f"wrote {len(list(OUT.glob('*.svg')))} slices for {len(projects)} projects")


if __name__ == "__main__":
    main()
