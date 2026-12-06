#!/usr/bin/env python3
"""Generate calm, high-craft monochrome GitHub Profile README SVGs (dual-theme, English v7)."""

from __future__ import annotations

import argparse
import datetime as dt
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
YEAR = dt.datetime.now(dt.timezone.utc).year
MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    createdAt
    repositories(first: 100, privacy: PUBLIC, ownerAffiliations: OWNER) {
      totalCount
      nodes {
        releases { totalCount }
      }
    }
    contributionsCollection(from: $from, to: $to) {
      restrictedContributionsCount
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
        "bg_sub": "#10151D",
        "chip": "#151B25",
        "chip_core": "#171F2C",
        "border": "#262C36",
        "chip_border": "#28303D",
        "chip_core_border": "#3A4556",
        "hairline": "#1D232D",
        "ink": "#F0F3F6",
        "ink_sub": "#C9D1D9",
        "muted": "#848D97",
        "dim": "#5A636E",
        "geo": "#E6EDF3",
        "core_dot": "#E6EDF3",
        "levels": {
            "NONE": "#161B22",
            "FIRST_QUARTILE": "#0E4429",
            "SECOND_QUARTILE": "#006D32",
            "THIRD_QUARTILE": "#26A641",
            "FOURTH_QUARTILE": "#39D353",
        },
        "cell_stroke": "#1F2630",
        "bar": "#26A641",
        "bar_hi": "#39D353",
        "bar_dim": "#1C222B",
    },
    "light": {
        "bg": "#FFFFFF",
        "bg_sub": "#FAFBFD",
        "chip": "#FFFFFF",
        "chip_core": "#F6F8FA",
        "border": "#D8DEE4",
        "chip_border": "#DDE3EA",
        "chip_core_border": "#B8C2CC",
        "hairline": "#EAECEF",
        "ink": "#18181B",
        "ink_sub": "#27272A",
        "muted": "#656D76",
        "dim": "#8C959F",
        "geo": "#18181B",
        "core_dot": "#18181B",
        "levels": {
            "NONE": "#EBEDF0",
            "FIRST_QUARTILE": "#9BE9A8",
            "SECOND_QUARTILE": "#40C463",
            "THIRD_QUARTILE": "#30A14E",
            "FOURTH_QUARTILE": "#216E39",
        },
        "cell_stroke": "#E1E4E8",
        "bar": "#40C463",
        "bar_hi": "#216E39",
        "bar_dim": "#EAECEF",
    },
}

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "ui-monospace, 'SFMono-Regular', Menlo, Consolas, monospace"


def fetch_graphql(login: str, token: str, year: int) -> dict:
    payload = json.dumps({
        "query": QUERY,
        "variables": {
            "login": login,
            "from": f"{year}-01-01T00:00:00Z",
            "to": f"{year}-12-31T23:59:59Z",
        },
    }).encode("utf-8")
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


def compute_stats(user: dict, year: int) -> dict:
    cc = user.get(f"y{year}") or user.get("y2026") or user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    weeks = cal["weeks"][-53:]
    days = [d for w in weeks for d in w["contributionDays"]]
    total = cal["totalContributions"]
    restricted = cc.get("restrictedContributionsCount", 0)
    active_days = sum(1 for d in days if d["contributionCount"] > 0)
    best = cur = 0
    for d in days:
        if d["contributionCount"] > 0:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    month_map: dict[int, int] = defaultdict(int)
    for d in days:
        if d["date"].startswith(f"{year}-"):
            month_map[int(d["date"][5:7])] += d["contributionCount"]
    months = [(m, month_map.get(m, 0)) for m in range(1, 13)]
    pub_repos = user["repositories"]["totalCount"]
    releases = sum(n["releases"]["totalCount"] for n in user["repositories"]["nodes"])
    return {
        "year": year,
        "weeks": weeks,
        "total": total,
        "has_private": restricted > 0,
        "active_days": active_days,
        "longest_streak": best,
        "months": months,
        "pub_repos": pub_repos,
        "releases": releases,
    }


def render_banner(theme: str) -> str:
    t = THEMES[theme]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="168" viewBox="0 0 1200 168" fill="none" role="img" aria-label="Johnson">
  <defs>
    <clipPath id="bc"><rect x="0.75" y="0.75" width="1198.5" height="166.5" rx="10"/></clipPath>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
    </style>
  </defs>
  <g clip-path="url(#bc)">
    <rect width="1200" height="168" fill="{t['bg']}"/>
    <g stroke="{t['geo']}" fill="none">
      <circle cx="1052" cy="84" r="142" stroke-opacity="0.055" stroke-width="1"/>
      <circle cx="1052" cy="84" r="96" stroke-opacity="0.085" stroke-width="1"/>
      <circle cx="1052" cy="84" r="50" stroke-opacity="0.115" stroke-width="1"/>
      <line x1="876" y1="84" x2="1200" y2="84" stroke-opacity="0.055" stroke-width="1"/>
      <line x1="1052" y1="0" x2="1052" y2="168" stroke-opacity="0.055" stroke-width="1"/>
      <line x1="956" y1="168" x2="1148" y2="0" stroke-opacity="0.045" stroke-width="1"/>
      <circle cx="1052" cy="84" r="2.4" fill="{t['geo']}" fill-opacity="0.28" stroke="none"/>
    </g>
    <text x="48" y="73" class="sans" font-size="38" font-weight="600" letter-spacing="-0.9" fill="{t['ink']}">Johnson</text>
    <text x="48" y="100" class="mono" font-size="12.5" fill="{t['muted']}">JiangYongSheng  ·  @johnson-0908</text>
    <line x1="48" y1="118" x2="82" y2="118" stroke="{t['border']}" stroke-width="1.2"/>
    <text x="48" y="140" class="sans" font-size="13.5" fill="{t['ink_sub']}">Independent Full-Stack Engineer  ·  Web Systems, Desktop Software &amp; AI Tooling</text>
    <text x="1152" y="140" text-anchor="end" class="sans" font-size="12" fill="{t['muted']}">Shenzhen, China</text>
  </g>
  <rect x="0.75" y="0.75" width="1198.5" height="166.5" rx="10" stroke="{t['border']}" stroke-width="1"/>
</svg>
'''


def render_activity(theme: str, s: dict) -> str:
    t = THEMES[theme]
    weeks = s["weeks"]
    cols = len(weeks)
    cell, gap = 15, 5
    step = cell + gap
    grid_w = cols * step - gap
    ox = (1200 - grid_w) // 2 + 16
    oy = 74

    seen_months: set[str] = set()
    month_labels = []
    last_x = -999
    for c, w in enumerate(weeks):
        if not w["contributionDays"]:
            continue
        first_date = w["contributionDays"][0]["date"]
        ym = first_date[:7]
        if ym not in seen_months and first_date.startswith(f"{s['year']}-"):
            seen_months.add(ym)
            mx = ox + c * step
            if mx - last_x >= 44:
                m_name = MONTH_NAMES[int(ym[5:7]) - 1]
                month_labels.append(f'<text x="{mx}" y="{oy - 8}" class="sans" font-size="10.5" fill="{t["muted"]}">{m_name}</text>')
                last_x = mx

    cells = []
    for c, w in enumerate(weeks):
        for r, d in enumerate(w["contributionDays"]):
            if r >= 7:
                continue
            lvl = d["contributionLevel"]
            fill = t["levels"].get(lvl, t["levels"]["NONE"])
            cells.append(
                f'<rect x="{ox + c * step}" y="{oy + r * step}" width="{cell}" height="{cell}" rx="2.8" '
                f'fill="{fill}" stroke="{t["cell_stroke"]}" stroke-width="0.6"/>'
            )

    lkeys = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
    legend = "".join(
        f'<rect x="{1048 + i * 14}" y="227" width="10" height="10" rx="2" fill="{t["levels"][k]}" stroke="{t["cell_stroke"]}" stroke-width="0.6"/>'
        for i, k in enumerate(lkeys)
    )

    months = s["months"]
    max_m = max((v for _, v in months), default=1) or 1
    mbars = []
    mx0, seg_w, seg_gap = 48, 52, 12
    for i, (m, val) in enumerate(months):
        bx = mx0 + i * (seg_w + seg_gap)
        fill_w = max(4, round((val / max_m) * seg_w)) if val > 0 else 0
        col = t["bar_hi"] if val == max_m and val > 0 else t["bar"]
        mbars.append(f'<text x="{bx}" y="228" class="mono" font-size="9" fill="{t["dim"]}">{MONTH_NAMES[m - 1]}</text>')
        if val > 0:
            mbars.append(f'<text x="{bx + seg_w}" y="228" text-anchor="end" class="mono" font-size="9" fill="{t["muted"]}">{val}</text>')
        mbars.append(f'<rect x="{bx}" y="233" width="{seg_w}" height="4" rx="2" fill="{t["bar_dim"]}"/>')
        if fill_w > 0:
            mbars.append(f'<rect x="{bx}" y="233" width="{fill_w}" height="4" rx="2" fill="{col}" opacity="0.9"/>')

    scope_label = "Contributions" if s["has_private"] else "Public contributions"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="256" viewBox="0 0 1200 256" fill="none" role="img" aria-label="{s['year']} Activity">
  <defs>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
    </style>
  </defs>
  <rect x="0.75" y="0.75" width="1198.5" height="254.5" rx="10" fill="{t['bg_sub']}" stroke="{t['border']}" stroke-width="1"/>

  <text x="48" y="32" class="sans" font-size="13" font-weight="600" fill="{t['ink']}">{s['year']} Activity</text>
  <text x="1152" y="32" text-anchor="end" class="sans" font-size="11.5" fill="{t['muted']}">{scope_label} <tspan class="mono" font-weight="600" fill="{t['ink']}">{s['total']:,}</tspan>   ·   Active days <tspan class="mono" font-weight="600" fill="{t['ink']}">{s['active_days']}</tspan>   ·   Releases <tspan class="mono" font-weight="600" fill="{t['ink']}">{s['releases']}</tspan>   ·   Longest streak <tspan class="mono" font-weight="600" fill="{t['ink']}">{s['longest_streak']}d</tspan></text>
  <line x1="48" y1="46" x2="1152" y2="46" stroke="{t['hairline']}" stroke-width="1"/>

  {"".join(month_labels)}
  <text x="{ox - 10}" y="{oy + 1 * step + 11}" text-anchor="end" class="sans" font-size="9.5" fill="{t['muted']}">Mon</text>
  <text x="{ox - 10}" y="{oy + 3 * step + 11}" text-anchor="end" class="sans" font-size="9.5" fill="{t['muted']}">Wed</text>
  <text x="{ox - 10}" y="{oy + 5 * step + 11}" text-anchor="end" class="sans" font-size="9.5" fill="{t['muted']}">Fri</text>
  <g>{"".join(cells)}</g>

  <line x1="48" y1="214" x2="1152" y2="214" stroke="{t['hairline']}" stroke-width="1"/>
  {"".join(mbars)}

  <text x="1040" y="236" text-anchor="end" class="sans" font-size="10" fill="{t['muted']}">Less</text>
  {legend}
  <text x="1122" y="236" class="sans" font-size="10" fill="{t['muted']}">More</text>
</svg>
'''


def render_stack(theme: str) -> str:
    t = THEMES[theme]
    dark = theme == "dark"

    rows = [
        ("Languages", [
            ("Go", "Go", "#38BDF8", "#0284C7", 82, True),
            ("TypeScript", "TS", "#60A5FA", "#2563EB", 132, True),
            ("Python", "Py", "#60A5FA", "#2B5B84", 104, False),
            ("Rust", "Rs", "#E5A98A", "#9A3412", 88, False),
            ("C#", "C#", "#C084FC", "#7E22CE", 78, False),
            ("Java", "Jv", "#FB923C", "#C2410C", 88, False),
        ]),
        ("Frontend", [
            ("Vue 3", "V", "#42B883", "#059669", 98, True),
            ("Nuxt", "N", "#34D399", "#047857", 88, False),
            ("Vite", "Vi", "#818CF8", "#4F46E5", 82, False),
            ("Ant Design Vue", "A", "#60A5FA", "#1D4ED8", 156, False),
            ("HTML / CSS", "</>", "#F97316", "#C2410C", 132, False),
        ]),
        ("Data & Messaging", [
            ("MySQL", "DB", "#60A5FA", "#1E40AF", 106, True),
            ("Redis", "Re", "#F87171", "#B91C1C", 102, True),
            ("Kafka", "Kf", "#CBD5E1", "#3F3F46", 94, False),
        ]),
        ("Desktop", [
            ("Tauri", "Ta", "#FBBF24", "#B45309", 92, False),
            (".NET / WPF", ".N", "#A78BFA", "#6D28D9", 128, False),
            ("VB.NET", "VB", "#818CF8", "#4338CA", 104, False),
            ("Fabric", "Fb", "#D6C5A9", "#78716C", 96, False),
            ("OTA Delivery", "↑", "#34D399", "#059669", 138, False),
        ]),
        ("Infrastructure", [
            ("Docker", "Dk", "#38BDF8", "#0369A1", 108, True),
            ("Nginx", "Nx", "#34D399", "#047857", 96, False),
            ("Linux", "Lx", "#FACC15", "#A16207", 92, False),
            ("GitHub Actions", "CI", "#60A5FA", "#1D4ED8", 160, True),
            ("1Panel", "1P", "#60A5FA", "#2563EB", 102, False),
        ]),
    ]

    row_els = []
    for r_idx, (cat, items) in enumerate(rows):
        ry = 62 + r_idx * 45
        if r_idx > 0:
            row_els.append(f'<line x1="48" y1="{ry - 7}" x2="1152" y2="{ry - 7}" stroke="{t["hairline"]}" stroke-width="1"/>')
        safe_cat = cat.replace("&", "&amp;")
        row_els.append(f'<text x="48" y="{ry + 20}" class="sans" font-size="12" font-weight="500" fill="{t["muted"]}">{safe_cat}</text>')
        cx = 198
        for name, glyph, dc, lc, w, core in items:
            col = dc if dark else lc
            c_bg = t["chip_core"] if core else t["chip"]
            c_bd = t["chip_core_border"] if core else t["chip_border"]
            fs = "8.5" if len(glyph) >= 3 else "9.5"
            safe_glyph = glyph.replace("<", "&lt;").replace(">", "&gt;")
            row_els.append(
                f'<rect x="{cx}" y="{ry}" width="{w}" height="31" rx="7" fill="{c_bg}" stroke="{c_bd}" stroke-width="1"/>'
                f'<rect x="{cx + 6}" y="{ry + 5.5}" width="20" height="20" rx="4.5" fill="{col}" fill-opacity="{"0.16" if dark else "0.11"}"/>'
                f'<text x="{cx + 16}" y="{ry + 18.8}" text-anchor="middle" class="mono" font-size="{fs}" font-weight="700" fill="{col}">{safe_glyph}</text>'
                f'<text x="{cx + 34}" y="{ry + 19.5}" class="mono" font-size="11.5" font-weight="{"600" if core else "400"}" fill="{t["ink"] if core else t["ink_sub"]}">{name}</text>'
            )
            if core:
                row_els.append(f'<circle cx="{cx + w - 10}" cy="{ry + 15.5}" r="2.2" fill="{t["core_dot"]}" opacity="0.65"/>')
            cx += w + 10

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="292" viewBox="0 0 1200 292" fill="none" role="img" aria-label="Tech Stack">
  <defs>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
    </style>
  </defs>
  <rect x="0.75" y="0.75" width="1198.5" height="290.5" rx="10" fill="{t['bg_sub']}" stroke="{t['border']}" stroke-width="1"/>
  <text x="48" y="32" class="sans" font-size="13" font-weight="600" fill="{t['ink']}">Tech Stack</text>
  <circle cx="1050" cy="28" r="2.4" fill="{t['core_dot']}" opacity="0.7"/>
  <text x="1059" y="32" class="sans" font-size="11" fill="{t['muted']}">Core</text>
  <circle cx="1102" cy="28" r="2.4" fill="none" stroke="{t['dim']}" stroke-width="1"/>
  <text x="1111" y="32" class="sans" font-size="11" fill="{t['muted']}">Regular</text>
  <line x1="48" y1="46" x2="1152" y2="46" stroke="{t['hairline']}" stroke-width="1"/>
  {"".join(row_els)}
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
            print("Missing GITHUB_TOKEN or PROFILE_TOKEN.", file=sys.stderr)
            return 1
        fetched = fetch_graphql(USERNAME, TOKEN, YEAR)
        has_pat = bool(os.environ.get("PROFILE_TOKEN"))
        if not has_pat and CACHE_JSON.exists():
            prev = json.loads(CACHE_JSON.read_text(encoding="utf-8"))
            prev_cc = prev.get(f"y{YEAR}") or prev.get("y2026") or prev.get("contributionsCollection", {})
            prev_t = prev_cc.get("contributionCalendar", {}).get("totalContributions", 0)
            new_t = fetched["contributionsCollection"]["contributionCalendar"]["totalContributions"]
            if new_t < prev_t:
                fetched["contributionsCollection"] = prev_cc
        user = fetched

    CACHE_JSON.write_text(json.dumps(user, ensure_ascii=False), encoding="utf-8")
    stats = compute_stats(user, YEAR)
    ASSETS.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        (ASSETS / f"banner-v7-{theme}.svg").write_text(render_banner(theme), encoding="utf-8")
        (ASSETS / f"activity-v7-{theme}.svg").write_text(render_activity(theme, stats), encoding="utf-8")
        (ASSETS / f"stack-v7-{theme}.svg").write_text(render_stack(theme), encoding="utf-8")

    print(f"OK year={stats['year']} total={stats['total']} private={stats['has_private']} active={stats['active_days']} releases={stats['releases']} streak={stats['longest_streak']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
