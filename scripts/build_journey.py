"""Render assets/journey.svg: monthly contributions since the account was created."""

import datetime

from contrib import Stats

YEAR_COLORS = {
    2023: ("#3b82f6", "#60a5fa"),
    2024: ("#8b5cf6", "#a78bfa"),
    2025: ("#ec4899", "#f472b6"),
    2026: ("#f59e0b", "#fbbf24"),
    2027: ("#10b981", "#34d399"),
}


def render(stats: Stats) -> str:
    months = stats.months
    keys = list(months)
    years = {y.year: y.total for y in stats.years}
    total, active, streak = stats.total, stats.active, stats.streak
    best_day, best_n = stats.best_day, stats.best_day_n

    width, height = 1200, 440
    left, right, top, bottom = 64, 40, 150, 360
    plot_w = width - left - right
    slot = plot_w / len(keys)
    bar_w = max(slot * 0.68, 2)
    peak = max(months.values()) or 1

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        'font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif">',
        "<defs>",
        '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#060914"/><stop offset="0.55" stop-color="#0b0b24"/><stop offset="1" stop-color="#140b2e"/></linearGradient>',
        '<filter id="aurora" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="70"/></filter>',
        '<pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r="1.1" fill="#fff" fill-opacity="0.09"/></pattern>',
        f'<clipPath id="card"><rect width="{width}" height="{height}" rx="22"/></clipPath>',
        '<linearGradient id="ink" x1="0" x2="1"><stop offset="0" stop-color="#60a5fa"/><stop offset="0.35" stop-color="#a78bfa"/>'
        '<stop offset="0.7" stop-color="#f472b6"/><stop offset="1" stop-color="#fbbf24"/></linearGradient>',
    ]
    for year, (dark, light) in YEAR_COLORS.items():
        parts.append(
            f'<linearGradient id="y{year}" x1="0" y1="1" x2="0" y2="0">'
            f'<stop offset="0" stop-color="{dark}"/><stop offset="1" stop-color="{light}"/></linearGradient>'
        )
    parts += [
        "</defs>",
        "<style>"
        ".bar{transform-box:fill-box;transform-origin:bottom;transform:scaleY(0);animation:grow .9s cubic-bezier(.2,.8,.2,1) forwards}"
        "@keyframes grow{to{transform:scaleY(1)}}"
        ".k{fill:#f8fafc;font-weight:800;font-size:38px;letter-spacing:-.02em}.l{fill:#94a3b8;font-size:11.5px;font-weight:700;letter-spacing:.16em}"
        ".yl{fill:#94a3b8;font-size:13px;font-weight:600}.yt{fill:#f8fafc;font-size:17px;font-weight:800}"
        "</style>",
        f'<g clip-path="url(#card)"><rect width="{width}" height="{height}" fill="url(#bg)"/>',
        '<g filter="url(#aurora)" opacity="0.45"><circle cx="1050" cy="120" r="230" fill="#78350f"/><circle cx="420" cy="420" r="220" fill="#4c1d95"/></g>',
        f'<rect width="{width}" height="{height}" fill="url(#dots)" opacity="0.8"/>',
    ]

    stats = [
        (f"{total:,}", "CONTRIBUTIONS"),
        (f"{active:,}", "ACTIVE DAYS"),
        (f"{streak}", "DAY BEST STREAK"),
        (f"{best_n}", f"IN ONE DAY · {datetime.date.fromisoformat(best_day):%b %d %Y}".upper()),
    ]
    for i, (value, label) in enumerate(stats):
        x = left + i * (plot_w / 4)
        parts.append(f'<text x="{x:.1f}" y="74" class="k">{value}</text>')
        parts.append(f'<text x="{x:.1f}" y="98" class="l">{label}</text>')

    parts.append(f'<line x1="{left}" y1="{bottom}" x2="{width - right}" y2="{bottom}" stroke="#334155"/>')

    year_spans: dict[int, list[float]] = {}
    for i, key in enumerate(keys):
        year = int(key[:4])
        h = months[key] / peak * (bottom - top)
        x = left + i * slot + (slot - bar_w) / 2
        delay = i * 0.03
        parts.append(
            f'<rect class="bar" style="animation-delay:{delay:.2f}s" x="{x:.1f}" y="{bottom - h:.1f}" '
            f'width="{bar_w:.1f}" height="{max(h, 1):.1f}" rx="2" fill="url(#y{year if year in YEAR_COLORS else 2027})">'
            f"<title>{key}: {months[key]} contributions</title></rect>"
        )
        year_spans.setdefault(year, []).append(left + i * slot + slot / 2)

    for year, xs in year_spans.items():
        mid = (xs[0] + xs[-1]) / 2
        parts.append(f'<text x="{mid:.1f}" y="{bottom + 30}" text-anchor="middle" class="yt">{year}</text>')
        parts.append(f'<text x="{mid:.1f}" y="{bottom + 52}" text-anchor="middle" class="yl">{years[year]:,}</text>')
        if xs[0] > left + slot:
            sep = xs[0] - slot / 2
            parts.append(f'<line x1="{sep:.1f}" y1="{top - 10}" x2="{sep:.1f}" y2="{bottom}" stroke="#1e293b" stroke-dasharray="3 4"/>')

    parts.append("</g>")
    parts.append(f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="22" fill="none" stroke="#fff" stroke-opacity="0.08"/>')
    parts.append(f'<rect x="60" y="{height - 2}" width="{width - 120}" height="2" fill="url(#ink)" opacity="0.8"/>')
    parts.append("</svg>")
    return "\n".join(parts)
