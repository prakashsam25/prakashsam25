"""Generate the static profile artwork: banner, timeline and the CompoundAI loop card."""

import math
import random
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
MONO_CHAR = 0.602

BLUE, VIOLET, PINK, AMBER = "#60a5fa", "#a78bfa", "#f472b6", "#fbbf24"


def common_defs(width: int, height: int) -> str:
    return f"""
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#060914"/><stop offset="0.55" stop-color="#0b0b24"/><stop offset="1" stop-color="#140b2e"/>
    </linearGradient>
    <linearGradient id="ink" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{width}" y2="0" spreadMethod="repeat">
      <stop offset="0" stop-color="{BLUE}"/><stop offset="0.25" stop-color="{VIOLET}"/>
      <stop offset="0.5" stop-color="{PINK}"/><stop offset="0.75" stop-color="{AMBER}"/><stop offset="1" stop-color="{BLUE}"/>
      <animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="{width} 0" dur="14s" repeatCount="indefinite"/>
    </linearGradient>
    <filter id="aurora" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="70"/></filter>
    <filter id="glow" x="-100%" y="-100%" width="300%" height="300%">
      <feGaussianBlur stdDeviation="3.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r="1.1" fill="#ffffff" fill-opacity="0.09"/></pattern>
    <radialGradient id="fade" cx="0.5" cy="0.4" r="0.75"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
    <mask id="dotmask"><rect width="{width}" height="{height}" fill="url(#fade)"/></mask>
    <clipPath id="card"><rect width="{width}" height="{height}" rx="22"/></clipPath>"""


def backdrop(width: int, height: int, blobs: list[tuple[float, float, float, str, str]]) -> str:
    out = [f'<rect width="{width}" height="{height}" fill="url(#bg)"/>', '<g filter="url(#aurora)" opacity="0.55">']
    for cx, cy, r, color, drift in blobs:
        out.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}">'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;{drift};0 0" dur="18s" repeatCount="indefinite"/></circle>'
        )
    out.append("</g>")
    out.append(f'<rect width="{width}" height="{height}" fill="url(#dots)" mask="url(#dotmask)"/>')
    return "\n".join(out)


def frame(width: int, height: int) -> str:
    return (
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="22" fill="none" stroke="#ffffff" stroke-opacity="0.08"/>'
        f'<rect x="60" y="{height - 2}" width="{width - 120}" height="2" fill="url(#ink)" opacity="0.8"/>'
    )


def svg(width: int, height: int, defs: str, body: str, style: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" font-family="{SANS}">\n'
        f"<defs>{defs}</defs>\n<style>{style}</style>\n"
        f'<g clip-path="url(#card)">\n{body}\n</g>\n{frame(width, height)}\n</svg>\n'
    )


def typewriter(lines: list[str], x: float, y: float, size: float, cycle: float) -> str:
    char = size * MONO_CHAR
    n = len(lines)
    out = []
    for i, text in enumerate(lines):
        w = len(text) * char + 2
        start, span = i / n, 1 / n
        keys = [0.0, start, start + span * 0.42, start + span * 0.86, start + span * 0.96, 1.0]
        widths = [0, 0, w, w, 0, 0]
        if start == 0:
            keys, widths = keys[1:], widths[1:]
        kt = ";".join(f"{k:.4f}" for k in keys)
        out.append(
            f'<clipPath id="tw{i}"><rect x="{x}" y="{y - size}" height="{size * 1.5}" width="0">'
            f'<animate attributeName="width" values="{";".join(f"{v:.1f}" for v in widths)}" keyTimes="{kt}" dur="{cycle}s" repeatCount="indefinite"/>'
            f"</rect></clipPath>"
            f'<text x="{x}" y="{y}" clip-path="url(#tw{i})" class="tw">{text}</text>'
            f'<rect y="{y - size * 0.82}" width="{size * 0.55}" height="{size * 1.02}" rx="1.5" fill="{PINK}" class="cursor" opacity="0">'
            f'<animate attributeName="x" values="{";".join(f"{x + v:.1f}" for v in widths)}" keyTimes="{kt}" dur="{cycle}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;{max(start, 0.0001):.4f};{start + span * 0.97:.4f};{min(start + span * 0.99, 0.9999):.4f};1" '
            f'dur="{cycle}s" repeatCount="indefinite" calcMode="discrete"/></rect>'
        )
    return "\n".join(out)


def neural_net(cx: float, top: float, bottom: float, seed: int = 7) -> str:
    rng = random.Random(seed)
    layers = [3, 5, 5, 4, 2]
    xs = [cx - 190 + i * 95 for i in range(len(layers))]
    nodes = []
    for lx, count in zip(xs, layers):
        gap = (bottom - top) / (count + 1)
        nodes.append([(lx, top + gap * (j + 1)) for j in range(count)])

    out = ['<g stroke="#a78bfa" stroke-opacity="0.16" stroke-width="1">']
    for a, b in zip(nodes, nodes[1:]):
        for x1, y1 in a:
            for x2, y2 in b:
                out.append(f'<line x1="{x1}" y1="{y1:.1f}" x2="{x2}" y2="{y2:.1f}"/>')
    out.append("</g>")

    colors = [BLUE, VIOLET, PINK, AMBER]
    out.append('<g filter="url(#glow)">')
    for k in range(14):
        path = [rng.choice(layer) for layer in nodes]
        d = "M" + " L".join(f"{x},{y:.1f}" for x, y in path)
        dur = rng.uniform(2.6, 3.8)
        begin = rng.uniform(0, 4)
        color = colors[k % len(colors)]
        out.append(
            f'<circle r="2.6" fill="{color}" opacity="0">'
            f'<animateMotion path="{d}" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.1;0.85;1" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f"</circle>"
        )
    out.append("</g>")

    for li, layer in enumerate(nodes):
        color = colors[min(li, len(colors) - 1)] if li < len(nodes) - 1 else AMBER
        for x, y in layer:
            delay = rng.uniform(0, 3)
            out.append(
                f'<circle cx="{x}" cy="{y:.1f}" r="8" fill="#0b0f24" stroke="{color}" stroke-width="1.6" stroke-opacity="0.9"/>'
                f'<circle cx="{x}" cy="{y:.1f}" r="3.4" fill="{color}" class="pulse" style="animation-delay:{delay:.2f}s" filter="url(#glow)"/>'
            )
    return "\n".join(out)


def chip(x: float, y: float, w: float, value: str, label: str, color: str) -> str:
    return (
        f'<g transform="translate({x},{y})">'
        f'<rect width="{w}" height="66" rx="14" fill="#ffffff" fill-opacity="0.045" stroke="#ffffff" stroke-opacity="0.10"/>'
        f'<rect x="16" y="15" width="3" height="36" rx="1.5" fill="{color}" filter="url(#glow)"/>'
        f'<text x="32" y="38" class="cv">{value}</text>'
        f'<text x="32" y="54" class="cl">{label}</text></g>'
    )


def banner() -> str:
    w, h = 1200, 440
    style = f"""
    .name{{font-size:82px;font-weight:800;letter-spacing:-0.035em}}
    .role{{fill:#ddd6fe;font-size:16px;font-weight:600;letter-spacing:0.26em}}
    .pill{{fill:#e2e8f0;font-size:11.5px;font-weight:600;letter-spacing:0.2em}}
    .tw{{fill:#cbd5e1;font-family:{MONO};font-size:19px}}
    .prompt{{fill:{PINK};font-family:{MONO};font-size:19px;font-weight:700}}
    .cv{{fill:#f8fafc;font-size:21px;font-weight:800}}
    .cl{{fill:#94a3b8;font-size:10px;font-weight:600;letter-spacing:0.14em}}
    .pulse{{animation:pulse 2.8s ease-in-out infinite}}
    @keyframes pulse{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}
    .live{{animation:live 1.8s ease-out infinite;transform-box:fill-box;transform-origin:center}}
    @keyframes live{{0%{{opacity:.8;transform:scale(1)}}100%{{opacity:0;transform:scale(3.2)}}}}
    .rise{{opacity:0;animation:rise .9s cubic-bezier(.2,.8,.2,1) forwards}}
    @keyframes rise{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}"""
    body = [
        backdrop(w, h, [
            (180, 60, 230, "#4c1d95", "60 40"),
            (620, 420, 240, "#9d174d", "-80 -30"),
            (1020, 120, 260, "#1e3a8a", "-60 50"),
        ]),
        '<g class="rise">',
        '<rect x="64" y="56" width="268" height="30" rx="15" fill="#ffffff" fill-opacity="0.05" stroke="#ffffff" stroke-opacity="0.12"/>',
        '<circle cx="84" cy="71" r="4" fill="#34d399"/><circle cx="84" cy="71" r="4" fill="#34d399" class="live"/>',
        '<text x="98" y="75.5" class="pill">BUILDING AI THAT COMPOUNDS</text>',
        "</g>",
        '<g class="rise" style="animation-delay:.12s">',
        '<text x="60" y="170" class="name" fill="url(#ink)">Prakash Samanta</text>',
        "</g>",
        '<g class="rise" style="animation-delay:.24s">',
        '<text x="64" y="212" class="role">LEAD AI/ML ENGINEER, TECHNICAL LEAD</text>',
        "</g>",
        '<g class="rise" style="animation-delay:.36s">',
        '<text x="64" y="268" class="prompt">❯</text>',
        typewriter(
            [
                "training agents that learn from every task",
                "turning evals into release gates",
                "shipping fixes to OWASP, Microsoft & HF",
                "3,500+ contributions, still compounding",
            ],
            x=90, y=268, size=19, cycle=18,
        ).replace("&", "&amp;"),
        "</g>",
        '<g class="rise" style="animation-delay:.5s">',
        chip(64, 318, 176, "3,500+", "CONTRIBUTIONS", BLUE),
        chip(252, 318, 176, "74×", "GROWTH SINCE 2023", PINK),
        chip(440, 318, 176, "8", "UPSTREAM PROJECTS", AMBER),
        "</g>",
        neural_net(cx=955, top=50, bottom=390),
    ]
    return svg(w, h, common_defs(w, h), "\n".join(body), style)


def timeline() -> str:
    w, h = 1200, 350
    years = [
        ("2023", "Hello, world", "31", "", ["Account opened July 17.", "August was the busiest month."], BLUE),
        ("2024", "Getting serious", "437", "14×", ["Active every month from April.", "November peaked at 87."], VIOLET),
        ("2025", "Shipping", "823", "1.9×", ["154 contributions in January.", "21 in a single day on Aug 12."], PINK),
        ("2026", "Compounding", "2,298+", "2.8×", ["A 12-day streak in June.", "86 contributions on June 22."], AMBER),
    ]
    style = """
    .yr{font-size:15px;font-weight:800;letter-spacing:0.2em}
    .tt{fill:#f8fafc;font-size:24px;font-weight:800;letter-spacing:-0.01em}
    .num{fill:#f8fafc;font-size:40px;font-weight:800;letter-spacing:-0.03em}
    .unit{fill:#64748b;font-size:11px;font-weight:700;letter-spacing:0.18em}
    .mult{font-size:13px;font-weight:800}
    .d{fill:#94a3b8;font-size:14px}
    .track{stroke-dasharray:1100;stroke-dashoffset:1100;animation:draw 2.2s cubic-bezier(.4,0,.2,1) forwards}
    @keyframes draw{to{stroke-dashoffset:0}}
    .col{opacity:0;animation:rise .8s cubic-bezier(.2,.8,.2,1) forwards}
    @keyframes rise{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}
    .halo{animation:halo 2.4s ease-out infinite;transform-box:fill-box;transform-origin:center}
    @keyframes halo{0%{opacity:.7;transform:scale(1)}100%{opacity:0;transform:scale(2.8)}}"""
    defs = common_defs(w, h) + (
        '<linearGradient id="track" x1="0" x2="1">'
        f'<stop offset="0" stop-color="{BLUE}"/><stop offset="0.35" stop-color="{VIOLET}"/>'
        f'<stop offset="0.7" stop-color="{PINK}"/><stop offset="1" stop-color="{AMBER}"/></linearGradient>'
    )
    body = [backdrop(w, h, [(200, 300, 200, "#1e3a8a", "40 -20"), (1000, 40, 220, "#78350f", "-40 30")])]
    col_w, x0, line_y = 270, 75, 64
    body.append(f'<line x1="{x0}" y1="{line_y}" x2="{x0 + col_w * 3 + 40}" y2="{line_y}" stroke="#ffffff" stroke-opacity="0.08" stroke-width="2"/>')
    body.append(f'<line x1="{x0}" y1="{line_y}" x2="{x0 + col_w * 3 + 40}" y2="{line_y}" stroke="url(#track)" stroke-width="2.5" class="track"/>')
    for i, (yr, title, num, mult, desc, color) in enumerate(years):
        x = x0 + i * col_w
        delay = 0.25 + i * 0.35
        body.append(f'<g class="col" style="animation-delay:{delay:.2f}s">')
        body.append(f'<circle cx="{x + 7}" cy="{line_y}" r="7" fill="{color}" filter="url(#glow)"/>')
        body.append(f'<circle cx="{x + 7}" cy="{line_y}" r="7" fill="none" stroke="{color}" stroke-width="2" class="halo" style="animation-delay:{delay:.2f}s"/>')
        body.append(f'<text x="{x}" y="{line_y + 52}" class="yr" fill="{color}">{yr}</text>')
        body.append(f'<text x="{x}" y="{line_y + 84}" class="tt">{title}</text>')
        body.append(f'<text x="{x}" y="{line_y + 140}" class="num">{num}</text>')
        num_w = len(num) * 23.5
        if mult:
            body.append(
                f'<rect x="{x + num_w + 10}" y="{line_y + 114}" width="{len(mult) * 9 + 20}" height="24" rx="12" fill="{color}" fill-opacity="0.16" stroke="{color}" stroke-opacity="0.55"/>'
                f'<text x="{x + num_w + 20}" y="{line_y + 130.5}" class="mult" fill="{color}">{mult}</text>'
            )
        body.append(f'<text x="{x}" y="{line_y + 162}" class="unit">CONTRIBUTIONS</text>')
        for j, line in enumerate(desc):
            body.append(f'<text x="{x}" y="{line_y + 198 + j * 22}" class="d">{line}</text>')
        body.append("</g>")
    return svg(w, h, defs, "\n".join(body), style)


def loop_card() -> str:
    w, h = 1200, 380
    style = f"""
    .eyebrow{{fill:#34d399;font-size:12px;font-weight:700;letter-spacing:0.24em}}
    .title{{font-size:52px;font-weight:800;letter-spacing:-0.03em}}
    .tag{{fill:#f8fafc;font-size:22px;font-weight:600}}
    .body{{fill:#94a3b8;font-size:15px}}
    .code{{fill:#cbd5e1;font-family:{MONO};font-size:13px}}
    .nl{{fill:#f8fafc;font-size:14px;font-weight:700}}
    .ns{{fill:#94a3b8;font-size:11.5px}}
    .num{{font-size:12px;font-weight:800}}
    .spin{{animation:spin 30s linear infinite;transform-origin:880px 190px}}
    @keyframes spin{{to{{transform:rotate(360deg)}}}}"""
    body = [backdrop(w, h, [(160, 340, 220, "#064e3b", "50 -30"), (900, 180, 240, "#4c1d95", "-40 30")])]
    body += [
        '<text x="64" y="84" class="eyebrow">● NOW BUILDING</text>',
        '<text x="60" y="146" class="title" fill="url(#ink)">CompoundAI</text>',
        '<text x="64" y="184" class="tag">Every task teaches.</text>',
        '<text x="64" y="222" class="body">A loop that turns any AI workflow into one that improves itself:</text>',
        '<text x="64" y="244" class="body">score every attempt, let humans fix only the uncertain cases, learn,</text>',
        '<text x="64" y="266" class="body">and ship a new version only when it beats the current one.</text>',
        '<rect x="64" y="292" width="420" height="40" rx="10" fill="#000000" fill-opacity="0.35" stroke="#ffffff" stroke-opacity="0.08"/>',
        f'<text x="82" y="317" class="code"><tspan fill="{PINK}">decision</tspan> = ReleaseGate().decide(new, current)</text>',
    ]

    cx, cy, r = 880, 190, 128
    stages = [
        ("Environment", "tasks + reward", BLUE),
        ("Episodes", "every attempt scored", VIOLET),
        ("Review", "humans fix the unsure", PINK),
        ("Improve", "memory · SFT · GRPO", AMBER),
        ("Release gate", "ship only if better", "#34d399"),
    ]
    body.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#ffffff" stroke-opacity="0.08" stroke-width="2"/>')
    body.append(
        f'<g class="spin"><circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="url(#ink)" stroke-width="2.5" '
        f'stroke-dasharray="120 684" stroke-linecap="round" filter="url(#glow)"/></g>'
    )
    ring = f"M{cx},{cy - r} a{r},{r} 0 1,1 -0.01,0"
    for k in range(3):
        body.append(
            f'<circle r="4.5" fill="#ffffff" filter="url(#glow)">'
            f'<animateMotion path="{ring}" dur="9s" begin="{k * 3}s" repeatCount="indefinite"/></circle>'
        )
    body.append(f'<text x="{cx}" y="{cy - 6}" text-anchor="middle" class="nl" style="font-size:15px">every task</text>')
    body.append(f'<text x="{cx}" y="{cy + 14}" text-anchor="middle" class="ns" style="font-size:13px">makes the next one better</text>')
    for i, (label, sub, color) in enumerate(stages):
        ang = -math.pi / 2 + i * 2 * math.pi / len(stages)
        nx, ny = cx + r * math.cos(ang), cy + r * math.sin(ang)
        body.append(f'<circle cx="{nx:.1f}" cy="{ny:.1f}" r="15" fill="#0b0f24" stroke="{color}" stroke-width="2"/>')
        body.append(f'<text x="{nx:.1f}" y="{ny + 4.5:.1f}" text-anchor="middle" class="num" fill="{color}">{i + 1}</text>')
        right = math.cos(ang) >= -0.01
        anchor = "start" if right else "end"
        lx = nx + (26 if right else -26)
        ly = ny + (-26 if i == 0 else 0)
        if i == 0:
            anchor, lx = "middle", nx
            ly = ny - 30
        body.append(f'<text x="{lx:.1f}" y="{ly - 2:.1f}" text-anchor="{anchor}" class="nl">{label}</text>')
        body.append(f'<text x="{lx:.1f}" y="{ly + 15:.1f}" text-anchor="{anchor}" class="ns">{sub}</text>')
    return svg(w, h, common_defs(w, h), "\n".join(body), style)


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / "hero.svg").write_text(banner())
    (ASSETS / "timeline.svg").write_text(timeline())
    (ASSETS / "compoundai.svg").write_text(loop_card())
    print("wrote hero.svg, timeline.svg, compoundai.svg")


if __name__ == "__main__":
    main()
