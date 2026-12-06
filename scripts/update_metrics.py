#!/usr/bin/env python3
"""Refresh assets/metrics-dark.svg and assets/metrics-light.svg from GitHub API."""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USERNAME", "johnson-0908")
TOKEN = os.environ.get("PROFILE_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

THEMES = {
    "dark": {
        "card_bg": "#0D121D",
        "card_border": "#212836",
        "num": "#F8FAFC",
        "label": "#94A3B8",
        "sub": "#64748B",
        "idx": "#475569",
        "accents": ["#38BDF8", "#818CF8", "#2DD4BF", "#A78BFA"],
    },
    "light": {
        "card_bg": "#F8FAFC",
        "card_border": "#CBD5E1",
        "num": "#0F172A",
        "label": "#475569",
        "sub": "#64748B",
        "idx": "#94A3B8",
        "accents": ["#0284C7", "#4F46E5", "#0D9488", "#7C3AED"],
    },
}

QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    repositories(first: 100, privacy: PUBLIC, ownerAffiliations: OWNER) {
      totalCount
      nodes {
        releases {
          totalCount
        }
      }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
      }
    }
  }
}
"""


def fetch_graphql(login: str, token: str) -> dict:
    payload = json.dumps({"query": QUERY, "variables": {"login": login}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "johnson-0908-profile-metrics",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GraphQL errors: {data['errors']}")
    return data["data"]["user"]


def read_previous_contributions() -> int:
    svg_path = ASSETS / "metrics-dark.svg"
    if not svg_path.exists():
        return 0
    text = svg_path.read_text(encoding="utf-8")
    match = re.search(r'font-size="32"[^>]*>(\d+)</text>\s*<text[^>]*>CONTRIBUTIONS', text)
    return int(match.group(1)) if match else 0


def render_svg(theme_name: str, stats: list[tuple[str, str, str]]) -> str:
    t = THEMES[theme_name]
    cards = []
    for i, (value, label, sub) in enumerate(stats):
        x = 1 + i * 304
        tx = x + 21
        ix = x + 263
        accent = t["accents"][i]
        cards.append(
            f"""  <!-- Card {i + 1} -->
  <rect x="{x}" y="1" width="286" height="112" rx="14" fill="{t['card_bg']}" stroke="{t['card_border']}" stroke-width="1.2"/>
  <rect x="{tx}" y="18" width="26" height="2.5" rx="1.25" fill="{accent}"/>
  <text x="{ix}" y="24" text-anchor="end" class="mono" font-size="10.5" fill="{t['idx']}">0{i + 1}</text>
  <text x="{tx}" y="62" class="sans" font-size="32" font-weight="700" letter-spacing="-0.8" fill="{t['num']}">{value}</text>
  <text x="{tx}" y="83" class="mono" font-size="10.5" font-weight="600" letter-spacing="0.7" fill="{t['label']}">{label}</text>
  <text x="{tx}" y="100" class="sans" font-size="11.5" fill="{t['sub']}">{sub}</text>"""
        )

    body = "\n\n".join(cards)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="114" viewBox="0 0 1200 114" fill="none" role="img" aria-label="GitHub Metrics Snapshot">
  <defs>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: ui-monospace, 'SFMono-Regular', 'JetBrains Mono', Menlo, Consolas, 'Liberation Mono', monospace; }}
    </style>
  </defs>

{body}
</svg>
"""


def main() -> int:
    if not TOKEN:
        print("Skipping metrics update: GITHUB_TOKEN or PROFILE_TOKEN not set.", file=sys.stderr)
        return 1

    user = fetch_graphql(USERNAME, TOKEN)
    repos = user["repositories"]
    public_repos = repos["totalCount"]
    shipped_releases = sum(node["releases"]["totalCount"] for node in repos["nodes"])
    fetched_contribs = user["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    since_year = user["createdAt"][:4]

    # Default GITHUB_TOKEN cannot see private contributions; avoid regressing the count
    # unless a dedicated PROFILE_TOKEN secret is provided.
    has_pat = bool(os.environ.get("PROFILE_TOKEN"))
    prev_contribs = read_previous_contributions()
    contributions = fetched_contribs if has_pat else max(fetched_contribs, prev_contribs)

    stats = [
        (str(contributions), "CONTRIBUTIONS (1Y)", "近一年提交与活跃贡献"),
        (str(shipped_releases), "SHIPPED RELEASES", "公开软件与 OTA 版本发布"),
        (str(public_repos), "PUBLIC REPOSITORIES", "含开源项目、指南与发布源"),
        (since_year, "ACTIVE SINCE", "持续交付全栈与 AI 工具"),
    ]

    for theme in ("dark", "light"):
        out = ASSETS / f"metrics-{theme}.svg"
        out.write_text(render_svg(theme, stats), encoding="utf-8")

    print(
        f"Updated metrics for {USERNAME}: "
        f"contributions={contributions}, releases={shipped_releases}, public_repos={public_repos}, since={since_year}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
