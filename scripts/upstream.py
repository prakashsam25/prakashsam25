"""Pull requests sent to other people's projects, from the GitHub search API."""

import json
import os
import re
import urllib.parse
import urllib.request
from dataclasses import dataclass, field

USER = "prakashsam25"
# Work happens in these organisations; it is not open source and never belongs on the profile.
EXCLUDED_OWNERS = {"rezolved", "Prakash-Rezolve"}


@dataclass
class PullRequest:
    number: int
    title: str
    url: str
    merged: bool


@dataclass
class Upstream:
    repo: str
    latest: str
    prs: list[PullRequest] = field(default_factory=list)
    stars: int = 0
    language: str = ""

    @property
    def merged(self) -> int:
        return sum(p.merged for p in self.prs)

    @property
    def open(self) -> int:
        return len(self.prs) - self.merged

    @property
    def titles(self) -> list[str]:
        return [p.title for p in self.prs]

    @property
    def url(self) -> str:
        return self.prs[0].url


def _get(url: str) -> dict:
    headers = {"User-Agent": f"{USER}-profile", "Accept": "application/vnd.github+json"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30).read())


def clean_title(title: str) -> str:
    title = re.sub(r"^(\s*\[[^\]]*\])+\s*", "", title)
    title = re.sub(r"^\w+(\([^)]*\))?!?:\s*", "", title).strip()
    return title[:1].upper() + title[1:]


def fetch_upstream(with_meta: bool = False) -> list[Upstream]:
    query = f"author:{USER} type:pr -user:{USER} " + " ".join(f"-user:{o}" for o in sorted(EXCLUDED_OWNERS))
    url = "https://api.github.com/search/issues?" + urllib.parse.urlencode(
        {"q": query, "per_page": 100, "sort": "created", "order": "desc"}
    )
    repos: dict[str, Upstream] = {}
    for item in _get(url)["items"]:
        name = item["repository_url"].split("/repos/")[1]
        if name.split("/")[0] in EXCLUDED_OWNERS:
            continue
        merged = bool((item.get("pull_request") or {}).get("merged_at"))
        if item["state"] != "open" and not merged:
            continue
        entry = repos.setdefault(name, Upstream(name, item["created_at"]))
        entry.prs.append(PullRequest(item["number"], clean_title(item["title"]), item["html_url"], merged))
        entry.latest = max(entry.latest, item["created_at"])
    for entry in repos.values():
        entry.prs.sort(key=lambda p: (p.merged, p.number), reverse=True)
        if with_meta:
            try:
                meta = _get(f"https://api.github.com/repos/{entry.repo}")
                entry.stars = meta.get("stargazers_count", 0)
                entry.language = meta.get("language") or ""
            except Exception:
                pass
    return sorted(repos.values(), key=lambda u: (u.merged > 0, u.latest), reverse=True)
