#!/usr/bin/env python3
"""从 GitHub API 刷新 assets/metrics-zh-dark.svg 和 assets/metrics-zh-light.svg。"""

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
        "tag": "#64748B",
        "accents": ["#38BDF8", "#818CF8", "#2DD4BF", "#A78BFA"],
    },
    "light": {
        "card_bg": "#F8FAFC",
        "card_border": "#CBD5E1",
        "num": "#0F172A",
        "label": "#475569",
        "tag": "#94A3B8",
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
    svg_path = ASSETS / "metrics-zh-dark.svg"
    if not svg_path.exists():
        return 0
    text = svg_path.read_text(encoding="utf-8")
    match = re.search(r'font-size="31"[^>]*>(\d+)</text>\s*<text[^>]*>代码提交与贡献', text)
    return int(match.group(1)) if match else 0


def render_svg(theme_name: str, stats: list[tuple[str, str, str]]) -> str:
    t = THEMES[theme_name]
    cards = []
    for i, (value, label, tag) in enumerate(stats):
        x = 1 + i * 304
        tx = x + 21
        ix = x + 263
        accent = t["accents"][i]
        cards.append(
            f"""  <!-- 0{i + 1} -->
  <rect x="{x}" y="1" width="286" height="104" rx="14" fill="{t['card_bg']}" stroke="{t['card_border']}" stroke-width="1.2"/>
  <rect x="{tx}" y="18" width="28" height="3" rx="1.5" fill="{accent}" class="b{i + 1}"/>
  <text x="{ix}" y="24" text-anchor="end" class="sans" font-size="11.5" fill="{t['tag']}">{tag}</text>
  <text x="{tx}" y="62" class="sans" font-size="31" font-weight="700" letter-spacing="-0.6" fill="{t['num']}">{value}</text>
  <text x="{tx}" y="86" class="sans" font-size="12.5" fill="{t['label']}">{label}</text>"""
        )

    body = "\n\n".join(cards)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="106" viewBox="0 0 1200 106" fill="none" role="img" aria-label="GitHub 活跃概览">
  <defs>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', 'Noto Sans SC', 'Segoe UI', sans-serif; }}
      .mono {{ font-family: ui-monospace, 'SFMono-Regular', 'JetBrains Mono', Menlo, Consolas, monospace; }}
      @keyframes breathe {{
        0%, 100% {{ opacity: 0.45; }}
        50% {{ opacity: 1; }}
      }}
      .b1 {{ animation: breathe 3.6s ease-in-out infinite; }}
      .b2 {{ animation: breathe 3.6s ease-in-out 0.9s infinite; }}
      .b3 {{ animation: breathe 3.6s ease-in-out 1.8s infinite; }}
      .b4 {{ animation: breathe 3.6s ease-in-out 2.7s infinite; }}
      @media (prefers-reduced-motion: reduce) {{
        .b1, .b2, .b3, .b4 {{ animation: none; opacity: 1; }}
      }}
    </style>
  </defs>

{body}
</svg>
"""


def main() -> int:
    if not TOKEN:
        print("跳过更新：未设置 GITHUB_TOKEN 或 PROFILE_TOKEN。", file=sys.stderr)
        return 1

    user = fetch_graphql(USERNAME, TOKEN)
    repos = user["repositories"]
    public_repos = repos["totalCount"]
    shipped_releases = sum(node["releases"]["totalCount"] for node in repos["nodes"])
    fetched_contribs = user["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    since_year = user["createdAt"][:4]

    has_pat = bool(os.environ.get("PROFILE_TOKEN"))
    prev_contribs = read_previous_contributions()
    contributions = fetched_contribs if has_pat else max(fetched_contribs, prev_contribs)

    stats = [
        (str(contributions), "代码提交与贡献", "近一年"),
        (str(shipped_releases), "公开版本发布", "累计"),
        (str(public_repos), "公开仓库", "当前"),
        (since_year, "加入 GitHub", "年份"),
    ]

    for theme in ("dark", "light"):
        out = ASSETS / f"metrics-zh-{theme}.svg"
        out.write_text(render_svg(theme, stats), encoding="utf-8")

    print(
        f"已刷新 {USERNAME} 数据: "
        f"contributions={contributions}, releases={shipped_releases}, public_repos={public_repos}, since={since_year}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
