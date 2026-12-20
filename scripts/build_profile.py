"""Refresh the open source table in the README."""

import re
import sys
from pathlib import Path

from upstream import USER, Upstream, fetch_upstream

README = Path(__file__).resolve().parent.parent / "README.md"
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
LIMIT = 12


def status(u: Upstream) -> str:
    parts = []
    if u.merged:
        parts.append("merged" if u.merged == 1 else f"{u.merged} merged")
    if u.open:
        parts.append("in review" if u.open == 1 else f"{u.open} in review")
    return " · ".join(parts)


def upstream_table(prs: list[Upstream]) -> str:
    rows = ["| Project | Change | Status |", "| --- | --- | --- |"]
    for u in prs[:LIMIT]:
        change = DESCRIPTIONS.get(u.repo) or "; ".join(t.replace("|", "\\|") for t in u.titles)
        link = f"https://github.com/{u.repo}/pulls?q=author%3A{USER}"
        rows.append(f"| [{u.repo}]({link}) | {change} | <sub>{status(u)}</sub> |")
    return "\n".join(rows)


def replace_section(text: str, name: str, content: str) -> str:
    pattern = re.compile(rf"(<!-- LIVE:{name}:START -->\n)(?:.*?\n)?(<!-- LIVE:{name}:END -->)", re.S)
    if not pattern.search(text):
        raise SystemExit(f"README is missing the LIVE:{name} markers")
    return pattern.sub(lambda m: m.group(1) + content + "\n" + m.group(2), text)


def main() -> int:
    prs = fetch_upstream()
    if not prs:
        print("no upstream pull requests found", file=sys.stderr)
        return 1
    README.write_text(replace_section(README.read_text(), "UPSTREAM", upstream_table(prs)))
    print(f"{len(prs)} upstream projects")
    return 0


if __name__ == "__main__":
    sys.exit(main())
