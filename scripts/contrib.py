"""Live GitHub data for the profile: the contribution calendar and upstream pull requests."""

import datetime
import json
import os
import re
import urllib.request
from collections import Counter
from dataclasses import dataclass, field

USER = "prakashsam25"
JOINED = datetime.date(2023, 7, 17)
START = datetime.date(2023, 7, 1)


def _get(url: str, accept: str = "text/html") -> bytes:
    headers = {"User-Agent": f"{USER}-profile", "Accept": accept}
    token = os.environ.get("GITHUB_TOKEN")
    if token and "api.github.com" in url:
        headers["Authorization"] = f"Bearer {token}"
    return urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30).read()


def fetch_days(today: datetime.date) -> dict[str, int]:
    days: dict[str, int] = {}
    for year in range(START.year, today.year + 1):
        html = _get(f"https://github.com/users/{USER}/contributions?from={year}-01-01&to={year}-12-31").decode()
        cells = dict(re.findall(r'data-date="([\d-]+)" id="(contribution-day-component-[\d-]+)"', html))
        tips = dict(re.findall(r'<tool-tip[^>]*for="(contribution-day-component-[\d-]+)"[^>]*>([^<]+)<', html))
        for date, cell_id in cells.items():
            match = re.match(r"(\d+)", tips.get(cell_id, ""))
            days[date] = int(match.group(1)) if match else 0
    last = (today + datetime.timedelta(days=1)).isoformat()
    return {d: n for d, n in sorted(days.items()) if START.isoformat() <= d <= last}


def _streak(dates: list[str], days: dict[str, int]) -> tuple[int, str, str]:
    best, run, run_start, span = 0, 0, "", ("", "")
    for date in dates:
        if days[date]:
            run_start = run_start if run else date
            run += 1
            if run > best:
                best, span = run, (run_start, date)
        else:
            run = 0
    return best, span[0], span[1]


@dataclass
class YearStats:
    year: int
    total: int
    best_day: str
    best_day_n: int
    best_month: str
    best_month_n: int
    streak: int


@dataclass
class Stats:
    days: dict[str, int]
    total: int
    active: int
    streak: int
    streak_from: str
    streak_to: str
    best_day: str
    best_day_n: int
    best_month: str
    best_month_n: int
    months: dict[str, int]
    years: list[YearStats]
    weekdays: list[int] = field(default_factory=list)

    @property
    def growth(self) -> float:
        first, last = self.years[0].total, self.years[-1].total
        return last / first if first else 0.0

    @property
    def weekend_share(self) -> float:
        return (self.weekdays[5] + self.weekdays[6]) / self.total if self.total else 0.0


def compute(days: dict[str, int]) -> Stats:
    dates = sorted(days)
    months: Counter[str] = Counter()
    weekdays = [0] * 7
    for date, n in days.items():
        months[date[:7]] += n
        weekdays[datetime.date.fromisoformat(date).weekday()] += n

    years = []
    for year in sorted({int(d[:4]) for d in dates}):
        ydates = [d for d in dates if d.startswith(str(year))]
        ymonths = {m: n for m, n in months.items() if m.startswith(str(year))}
        bd = max(ydates, key=lambda d: days[d])
        bm = max(ymonths, key=ymonths.get)
        years.append(YearStats(year, sum(days[d] for d in ydates), bd, days[bd], bm, ymonths[bm], _streak(ydates, days)[0]))

    streak, s_from, s_to = _streak(dates, days)
    best_day = max(dates, key=lambda d: days[d])
    best_month = max(months, key=months.get)
    return Stats(
        days=days, total=sum(days.values()), active=sum(1 for n in days.values() if n),
        streak=streak, streak_from=s_from, streak_to=s_to,
        best_day=best_day, best_day_n=days[best_day], best_month=best_month, best_month_n=months[best_month],
        months=dict(sorted(months.items())), years=years, weekdays=weekdays,
    )


@dataclass
class Upstream:
    repo: str
    titles: list[str]
    merged: int
    open: int
    latest: str


def _clean_title(title: str) -> str:
    title = re.sub(r"^\w+(\([^)]*\))?!?:\s*", "", title).strip()
    return title[:1].upper() + title[1:]


def fetch_upstream() -> list[Upstream]:
    url = f"https://api.github.com/search/issues?q=author:{USER}+type:pr+-user:{USER}&per_page=100&sort=created&order=desc"
    items = json.loads(_get(url, "application/vnd.github+json"))["items"]
    repos: dict[str, Upstream] = {}
    for item in items:
        merged = bool((item.get("pull_request") or {}).get("merged_at"))
        if item["state"] != "open" and not merged:
            continue
        name = item["repository_url"].split("/repos/")[1]
        entry = repos.setdefault(name, Upstream(name, [], 0, 0, item["created_at"]))
        entry.titles.append(_clean_title(item["title"]))
        entry.merged += merged
        entry.open += not merged
        entry.latest = max(entry.latest, item["created_at"])
    return sorted(repos.values(), key=lambda u: (u.merged, u.latest), reverse=True)
