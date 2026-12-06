#!/usr/bin/env python3
"""生成沉稳黑白灰风格的 GitHub Profile README SVG（明暗双主题）。"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USERNAME", "johnson-0908")
TOKEN = os.environ.get("PROFILE_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
CACHE_JSON = ROOT / "scripts" / "contrib_snapshot.json"

QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    repositories(first: 100, privacy: PUBLIC, ownerAffiliations: OWNER) {
      totalCount
      nodes {
        releases { totalCount }
      }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
            contributionLevel
          }
        }
      }
    }
  }
}
"""

THEMES = {
    "dark": {
        "bg": "#0D1117",
        "bg_sub": "#11161F",
        "border": "#262C36",
        "hairline": "#1D222B",
        "ink": "#F0F3F6",
        "ink_sub": "#B1BAC4",
        "muted": "#7D8590",
        "dim": "#545D68",
        "geo": "#E6EDF3",
        "bar": "#484F58",
        "bar_hi": "#E6EDF3",
        "line": "#C9D1D9",
        "area": "#C9D1D9",
    },
    "light": {
        "bg": "#FFFFFF",
        "bg_sub": "#F8F9FA",
        "border": "#D8DEE4",
        "hairline": "#EAECEF",
        "ink": "#18181B",
        "ink_sub": "#3F3F46",
        "muted": "#71717A",
        "dim": "#A1A1AA",
        "geo": "#18181B",
        "bar": "#D4D4D8",
        "bar_hi": "#18181B",
        "line": "#27272A",
        "area": "#27272A",
    },
}

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', 'Noto Sans SC', 'Segoe UI', sans-serif"
FONT_MONO = "ui-monospace, 'SFMono-Regular', Menlo, Consolas, monospace"


def fetch_graphql(login: str, token: str) -> dict:
    payload = json.dumps({"query": QUERY, "variables": {"login": login}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "johnson-0908-profile",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GraphQL errors: {data['errors']}")
    return data["data"]["user"]


def compute_stats(user: dict) -> dict:
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"][-53:]
    days = [d for w in weeks for d in w["contributionDays"]]
    total = cal["totalContributions"]
    active_days = sum(1 for d in days if d["contributionCount"] > 0)
    best = cur = 0
    for d in days:
        if d["contributionCount"] > 0:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    weekly_totals = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks[-26:]]
    month_map: dict[str, int] = defaultdict(int)
    for d in days:
        month_map[d["date"][:7]] += d["contributionCount"]
    months = sorted(month_map.items())[-12:]
    pub_repos = user["repositories"]["totalCount"]
    releases = sum(n["releases"]["totalCount"] for n in user["repositories"]["nodes"])
    return {
        "total": total,
        "active_days": active_days,
        "longest_streak": best,
        "weekly_totals": weekly_totals,
        "months": months,
        "pub_repos": pub_repos,
        "releases": releases,
    }


def render_banner(theme: str) -> str:
    t = THEMES[theme]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="176" viewBox="0 0 1200 176" fill="none" role="img" aria-label="Johnson">
  <defs>
    <clipPath id="bc"><rect x="0.75" y="0.75" width="1198.5" height="174.5" rx="10"/></clipPath>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
    </style>
  </defs>

  <g clip-path="url(#bc)">
    <rect width="1200" height="176" fill="{t['bg']}"/>

    <!-- 极简建筑几何线稿（纯单色低透明度） -->
    <g stroke="{t['geo']}" fill="none">
      <circle cx="1048" cy="88" r="142" stroke-opacity="0.06" stroke-width="1"/>
      <circle cx="1048" cy="88" r="98" stroke-opacity="0.09" stroke-width="1"/>
      <circle cx="1048" cy="88" r="54" stroke-opacity="0.12" stroke-width="1"/>
      <line x1="870" y1="88" x2="1200" y2="88" stroke-opacity="0.06" stroke-width="1"/>
      <line x1="1048" y1="0" x2="1048" y2="176" stroke-opacity="0.06" stroke-width="1"/>
      <line x1="948" y1="176" x2="1148" y2="0" stroke-opacity="0.05" stroke-width="1"/>
      <circle cx="1048" cy="88" r="2.5" fill="{t['geo']}" fill-opacity="0.28" stroke="none"/>
    </g>

    <!-- 左侧排版 -->
    <text x="52" y="78" class="sans" font-size="40" font-weight="600" letter-spacing="-0.8" fill="{t['ink']}">Johnson</text>
    <text x="52" y="106" class="mono" font-size="13" fill="{t['muted']}">JiangYongSheng  ·  @johnson-0908</text>
    <line x1="52" y1="124" x2="88" y2="124" stroke="{t['border']}" stroke-width="1.2"/>
    <text x="52" y="146" class="sans" font-size="13.5" fill="{t['ink_sub']}">独立全栈开发者 · 专注 Web 系统、桌面软件与 AI 工程实践</text>

    <!-- 右下克制注记 -->
    <text x="1148" y="146" text-anchor="end" class="sans" font-size="12" fill="{t['muted']}">中国 · 深圳</text>
  </g>

  <rect x="0.75" y="0.75" width="1198.5" height="174.5" rx="10" stroke="{t['border']}" stroke-width="1"/>
</svg>
'''


def render_activity(theme: str, s: dict) -> str:
    t = THEMES[theme]
    # 左侧：近 26 周折线
    wt = s["weekly_totals"] or [0] * 26
    mw = max(wt) if max(wt) > 0 else 1
    gx, gy, gw, gh = 48, 70, 504, 52
    pts = [f"{gx + (i / max(1, len(wt) - 1)) * gw:.1f},{gy + gh - (v / mw) * (gh - 6) - 2:.1f}" for i, v in enumerate(wt)]
    poly = " ".join(pts)
    area = f"{gx},{gy + gh} {poly} {gx + gw},{gy + gh}"

    # 右侧：近 12 个月柱状图
    months = s["months"]
    mm = max((v for _, v in months), default=1) or 1
    bars = []
    bx0, by_base, bw, bgap, max_h = 648, 122, 26, 17, 50
    for i, (ym, val) in enumerate(months):
        bx = bx0 + i * (bw + bgap)
        bh = max(3, (val / mm) * max_h) if val > 0 else 2
        by = by_base - bh
        col = t["bar_hi"] if val == mm and val > 0 else (t["bar"] if val > 0 else t["hairline"])
        bars.append(f'<rect x="{bx}" y="{by:.1f}" width="{bw}" height="{bh:.1f}" rx="2" fill="{col}"/>')
        bars.append(f'<text x="{bx + bw / 2:.1f}" y="138" text-anchor="middle" class="mono" font-size="9.5" fill="{t["muted"]}">{int(ym[5:7])}月</text>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="156" viewBox="0 0 1200 156" fill="none" role="img" aria-label="开发活跃度概览">
  <defs>
    <linearGradient id="ag" x1="0" y1="70" x2="0" y2="124" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['area']}" stop-opacity="0.11"/>
      <stop offset="100%" stop-color="{t['area']}" stop-opacity="0"/>
    </linearGradient>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
    </style>
  </defs>

  <rect x="0.75" y="0.75" width="1198.5" height="154.5" rx="10" fill="{t['bg_sub']}" stroke="{t['border']}" stroke-width="1"/>

  <!-- 顶部汇总栏 -->
  <text x="48" y="34" class="sans" font-size="12" font-weight="600" fill="{t['ink']}">开发活跃概览</text>
  <text x="1152" y="34" text-anchor="end" class="sans" font-size="12" fill="{t['muted']}">近一年提交 <tspan class="mono" font-weight="600" fill="{t['ink']}">{s['total']}</tspan>   ·   活跃天数 <tspan class="mono" font-weight="600" fill="{t['ink']}">{s['active_days']}</tspan>   ·   公开版本 <tspan class="mono" font-weight="600" fill="{t['ink']}">{s['releases']}</tspan>   ·   最长连续 <tspan class="mono" font-weight="600" fill="{t['ink']}">{s['longest_streak']}</tspan> 天</text>
  <line x1="48" y1="48" x2="1152" y2="48" stroke="{t['hairline']}" stroke-width="1"/>

  <!-- 左：26 周提交趋势 -->
  <text x="48" y="65" class="sans" font-size="10.5" fill="{t['dim']}">近 26 周趋势</text>
  <line x1="48" y1="122" x2="552" y2="122" stroke="{t['hairline']}" stroke-width="1"/>
  <polygon points="{area}" fill="url(#ag)"/>
  <polyline points="{poly}" fill="none" stroke="{t['line']}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
  <text x="48" y="138" class="mono" font-size="9.5" fill="{t['muted']}">-26w</text>
  <text x="552" y="138" text-anchor="end" class="sans" font-size="9.5" fill="{t['muted']}">本周</text>

  <!-- 中缝分割线 -->
  <line x1="600" y1="60" x2="600" y2="138" stroke="{t['hairline']}" stroke-width="1"/>

  <!-- 右：12 个月分布 -->
  <text x="648" y="65" class="sans" font-size="10.5" fill="{t['dim']}">近 12 个月分布</text>
  <line x1="648" y1="122" x2="1148" y2="122" stroke="{t['hairline']}" stroke-width="1"/>
  {"".join(bars)}
</svg>
'''


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input")
    args = parser.parse_args()

    if args.input:
        raw = json.loads(Path(args.input).read_text(encoding="utf-8"))
        user = raw["data"].get("viewer") or raw["data"]["user"]
    else:
        if not TOKEN:
            print("未设置 GITHUB_TOKEN 或 PROFILE_TOKEN。", file=sys.stderr)
            return 1
        fetched = fetch_graphql(USERNAME, TOKEN)
        has_pat = bool(os.environ.get("PROFILE_TOKEN"))
        if not has_pat and CACHE_JSON.exists():
            prev = json.loads(CACHE_JSON.read_text(encoding="utf-8"))
            if (
                fetched["contributionsCollection"]["contributionCalendar"]["totalContributions"]
                < prev["contributionsCollection"]["contributionCalendar"]["totalContributions"]
            ):
                fetched["contributionsCollection"] = prev["contributionsCollection"]
        user = fetched

    CACHE_JSON.write_text(json.dumps(user, ensure_ascii=False), encoding="utf-8")
    stats = compute_stats(user)
    ASSETS.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        (ASSETS / f"banner-v5-{theme}.svg").write_text(render_banner(theme), encoding="utf-8")
        (ASSETS / f"activity-v5-{theme}.svg").write_text(render_activity(theme, stats), encoding="utf-8")

    print(f"OK total={stats['total']} active={stats['active_days']} releases={stats['releases']} streak={stats['longest_streak']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
