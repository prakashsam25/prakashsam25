"""Rebuild assets/journey.svg from the public GitHub contribution calendar."""

import datetime
import re
import sys
import urllib.request
from pathlib import Path

USER = "prakashsam25"
START = datetime.date(2023, 7, 1)
OUT = Path(__file__).resolve().parent.parent / "assets" / "journey.svg"

YEAR_COLORS = {
    2023: ("#3b82f6", "#60a5fa"),
    2024: ("#8b5cf6", "#a78bfa"),
    2025: ("#ec4899", "#f472b6"),
    2026: ("#f59e0b", "#fbbf24"),
    2027: ("#10b981", "#34d399"),
}


def fetch_days(today: datetime.date) -> dict[str, int]:
    days: dict[str, int] = {}
    for year in range(START.year, today.year + 1):
        url = f"https://github.com/users/{USER}/contributions?from={year}-01-01&to={year}-12-31"
        req = urllib.request.Request(url, headers={"User-Agent": "journey-builder"})
        html = urllib.request.urlopen(req, timeout=30).read().decode()
        cells = dict(re.findall(r'data-date="([\d-]+)" id="(contribution-day-component-[\d-]+)"', html))
        tips = dict(re.findall(r'<tool-tip[^>]*for="(contribution-day-component-[\d-]+)"[^>]*>([^<]+)<', html))
        for date, cell_id in cells.items():
            match = re.match(r"(\d+)", tips.get(cell_id, ""))
            days[date] = int(match.group(1)) if match else 0
    return {d: n for d, n in days.items() if START.isoformat() <= d <= today.isoformat()}


def longest_streak(days: dict[str, int]) -> int:
    best = run = 0
    for date in sorted(days):
        run = run + 1 if days[date] else 0
        best = max(best, run)
    return best


def render(days: dict[str, int]) -> str:
    months: dict[str, int] = {}
    for date, n in days.items():
        months[date[:7]] = months.get(date[:7], 0) + n
    keys = sorted(months)
    years: dict[int, int] = {}
    for key in keys:
        years[int(key[:4])] = years.get(int(key[:4]), 0) + months[key]

    total = sum(days.values())
    active = sum(1 for n in days.values() if n)
    streak = longest_streak(days)
    best_day, best_n = max(days.items(), key=lambda kv: kv[1])

    width, height = 880, 360
    left, right, top, bottom = 40, 20, 120, 300
    plot_w = width - left - right
    slot = plot_w / len(keys)
    bar_w = max(slot * 0.68, 2)
    peak = max(months.values()) or 1

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        'font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif">',
        "<defs>",
        '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#0b1020"/><stop offset="1" stop-color="#151a33"/></linearGradient>',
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
        ".k{fill:#f8fafc;font-weight:700;font-size:26px}.l{fill:#94a3b8;font-size:12px;letter-spacing:.06em}"
        ".yl{fill:#cbd5e1;font-size:12px;font-weight:600}.yt{fill:#f8fafc;font-size:15px;font-weight:700}"
        "</style>",
        f'<rect width="{width}" height="{height}" rx="16" fill="url(#bg)"/>',
    ]

    stats = [
        (f"{total:,}", "CONTRIBUTIONS"),
        (f"{active:,}", "ACTIVE DAYS"),
        (f"{streak}", "DAY BEST STREAK"),
        (f"{best_n}", f"IN ONE DAY · {datetime.date.fromisoformat(best_day):%b %d %Y}".upper()),
    ]
    for i, (value, label) in enumerate(stats):
        x = left + i * (plot_w / 4)
        parts.append(f'<text x="{x:.1f}" y="52" class="k">{value}</text>')
        parts.append(f'<text x="{x:.1f}" y="72" class="l">{label}</text>')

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
        parts.append(f'<text x="{mid:.1f}" y="{bottom + 22}" text-anchor="middle" class="yt">{year}</text>')
        parts.append(f'<text x="{mid:.1f}" y="{bottom + 40}" text-anchor="middle" class="yl">{years[year]:,}</text>')
        if xs[0] > left + slot:
            sep = xs[0] - slot / 2
            parts.append(f'<line x1="{sep:.1f}" y1="{top - 10}" x2="{sep:.1f}" y2="{bottom}" stroke="#1e293b" stroke-dasharray="3 4"/>')

    parts.append("</svg>")
    return "\n".join(parts)


def main() -> int:
    days = fetch_days(datetime.date.today())
    if not days:
        print("no contribution data found", file=sys.stderr)
        return 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(render(days))
    print(f"wrote {OUT} ({sum(days.values())} contributions)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
