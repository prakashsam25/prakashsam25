"""Twelve months of contributions, from the GitHub GraphQL API.

Private work only ever appears as anonymous daily counts, the same numbers the public profile shows.
"""

import json
import os
import urllib.request
from dataclasses import dataclass
from datetime import date

from upstream import USER

LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel weekday } }
      }
      totalCommitContributions
      totalPullRequestContributions
      totalPullRequestReviewContributions
      totalIssueContributions
      restrictedContributionsCount
    }
  }
}
"""


@dataclass
class Day:
    date: date
    count: int
    level: int
    weekday: int


@dataclass
class Activity:
    weeks: list[list[Day]]
    total: int
    commits: int
    pull_requests: int
    reviews: int
    issues: int
    private: int

    @property
    def days(self) -> list[Day]:
        return [d for week in self.weeks for d in week]

    @property
    def active_days(self) -> int:
        return sum(d.count > 0 for d in self.days)

    @property
    def busiest(self) -> Day:
        return max(self.days, key=lambda d: d.count)

    def streaks(self) -> tuple[int, int]:
        longest = run = 0
        for d in self.days:
            run = run + 1 if d.count else 0
            longest = max(longest, run)
        days = self.days
        if days and days[-1].count == 0:
            days = days[:-1]
        current = 0
        for d in reversed(days):
            if not d.count:
                break
            current += 1
        return current, longest


def fetch_activity() -> Activity:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("GITHUB_TOKEN is required for the contribution calendar")
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"Bearer {token}", "User-Agent": f"{USER}-profile"},
    )
    data = json.loads(urllib.request.urlopen(request, timeout=30).read())["data"]["user"]["contributionsCollection"]
    calendar = data["contributionCalendar"]
    weeks = [
        [
            Day(date.fromisoformat(d["date"]), d["contributionCount"], LEVELS[d["contributionLevel"]], d["weekday"])
            for d in week["contributionDays"]
        ]
        for week in calendar["weeks"]
    ]
    return Activity(
        weeks=weeks,
        total=calendar["totalContributions"],
        commits=data["totalCommitContributions"],
        pull_requests=data["totalPullRequestContributions"],
        reviews=data["totalPullRequestReviewContributions"],
        issues=data["totalIssueContributions"],
        private=data["restrictedContributionsCount"],
    )
