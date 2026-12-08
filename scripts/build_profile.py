"""Regenerate every live part of the profile: hero, timeline, chart and README sections."""

import datetime
import re
import sys
from pathlib import Path

from build_art import banner, timeline
from build_journey import render as journey
from contrib import JOINED, USER, Upstream, compute, fetch_days, fetch_upstream

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
README = ROOT / "README.md"
DESCRIPTIONS = {
    "OWASP/legacy2mcp": "IBM Db2 LUW, Firebird and SAP SQL Anywhere database dialects",
    "microsoft/powerquery-language-services": "Fix duplicate field projection inference",
    "huggingface/controlnet_aux": "Compatibility with the MediaPipe Tasks API",
    "scylladb/python-driver": "Scheduler drains callbacks when the executor rejects work",
    "Nayjest/ai-microcore": "Repair Gemma JSON key artifacts",
    "Aspian-Alliance/agent-rulebook": "Deterministic Cline rules target",
    "oclif/plugin-not-found": "Render help for accepted suggestions",
    "sillsdev/appbuilder-pwa": "Polyfill `Array.toSorted` for older Safari",
}
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def _range(a: str, b: str) -> str:
    da, db = datetime.date.fromisoformat(a), datetime.date.fromisoformat(b)
    if (da.year, da.month) == (db.year, db.month):
        return f"{da:%B} {da.day}–{db.day}, {da.year}"
    return f"{da:%b} {da.day} – {db:%b} {db.day}, {db.year}"


def facts(stats, today: datetime.date) -> str:
    busiest = max(range(7), key=lambda i: stats.weekdays[i])
    month = datetime.date.fromisoformat(stats.best_month + "-01")
    best = datetime.date.fromisoformat(stats.best_day)
    first, last = stats.years[0], stats.years[-1]
    return "\n".join([
        f"- **{stats.active:,} active days** out of the {(today - JOINED).days:,} since the account was created.",
        f"- **{WEEKDAYS[busiest]} is my power day** with {stats.weekdays[busiest]:,} contributions, the most of any weekday. "
        f"Weekends account for only about {stats.weekend_share:.0%}.",
        f"- **{month:%B %Y} was the biggest month ever** with {stats.best_month_n:,} contributions.",
        f"- **Longest streak: {stats.streak} days** ({_range(stats.streak_from, stats.streak_to)}).",
        f"- **Biggest single day: {stats.best_day_n}** contributions on {best:%B} {best.day}, {best.year}.",
        f"- **{stats.growth:.0f}× growth** from {first.year} to {last.year}.",
    ])


def _badge(label: str, value: str, color: str) -> str:
    return f"![{label}](https://img.shields.io/badge/{label}-{value}-{color}?style=flat-square)"


def upstream_table(prs: list[Upstream]) -> str:
    rows = ["| Project | Contribution | Status |", "| --- | --- | --- |"]
    for u in prs:
        titles = DESCRIPTIONS.get(u.repo) or "; ".join(t.replace("|", "\\|") for t in u.titles)
        status = []
        if u.merged:
            status.append(_badge("merged", str(u.merged), "8b5cf6"))
        if u.open:
            status.append(_badge("review", "open" if u.open == 1 else f"{u.open}%20open", "22c55e"))
        rows.append(f"| [{u.repo}](https://github.com/{u.repo}/pulls?q=author%3A{USER}) | {titles} | {' '.join(status)} |")
    return "\n".join(rows)


def replace_section(text: str, name: str, content: str) -> str:
    pattern = re.compile(rf"(<!-- LIVE:{name}:START -->\n)(?:.*?\n)?(<!-- LIVE:{name}:END -->)", re.S)
    if not pattern.search(text):
        raise SystemExit(f"README is missing the LIVE:{name} markers")
    return pattern.sub(lambda m: m.group(1) + content + "\n" + m.group(2), text)


def main() -> int:
    today = datetime.date.today()
    days = fetch_days(today)
    if not days or not sum(days.values()):
        print("no contribution data found", file=sys.stderr)
        return 1
    stats = compute(days)
    prs = fetch_upstream()

    ASSETS.mkdir(exist_ok=True)
    (ASSETS / "hero.svg").write_text(banner(stats, len(prs)))
    (ASSETS / "timeline.svg").write_text(timeline(stats))
    (ASSETS / "journey.svg").write_text(journey(stats))

    text = README.read_text()
    text = replace_section(text, "FACTS", facts(stats, today))
    text = replace_section(text, "UPSTREAM", upstream_table(prs))
    README.write_text(text)

    print(f"{stats.total:,} contributions, {stats.active} active days, {len(prs)} upstream projects")
    return 0


if __name__ == "__main__":
    sys.exit(main())
