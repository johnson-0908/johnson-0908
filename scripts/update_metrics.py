#!/usr/bin/env python3
"""生成极简极客风 GitHub Profile README 动态 SVG（明暗双主题）。"""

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
        "bg": "#0A0E15",
        "bg2": "#0E1420",
        "bar": "#101724",
        "panel": "#0C111B",
        "chip": "#131C2D",
        "border": "#1F2A3C",
        "border_sub": "#172030",
        "text": "#F1F5F9",
        "text_sub": "#CBD5E1",
        "muted": "#94A3B8",
        "dim": "#64748B",
        "dot": "#243044",
        "accent": "#38BDF8",
        "accent2": "#818CF8",
        "green": "#34D399",
        "amber": "#FBBF24",
        "purple": "#A78BFA",
        "rose": "#FB7185",
        "levels": {
            "NONE": "#141C2A",
            "FIRST_QUARTILE": "#0E4429",
            "SECOND_QUARTILE": "#006D32",
            "THIRD_QUARTILE": "#26A641",
            "FOURTH_QUARTILE": "#39D353",
        },
        "cell_stroke": "#1A2333",
        "snake": ["#38BDF8", "#22D3EE", "#2DD4BF", "#34D399", "#60A5FA", "#818CF8", "#A78BFA", "#6366F1"],
        "eye": "#080B12",
        "scan": "#38BDF8",
        "scan_op": "0.035",
    },
    "light": {
        "bg": "#FFFFFF",
        "bg2": "#F8FAFC",
        "bar": "#F1F5F9",
        "panel": "#F9FBFD",
        "chip": "#FFFFFF",
        "border": "#CBD5E1",
        "border_sub": "#E2E8F0",
        "text": "#0F172A",
        "text_sub": "#1E293B",
        "muted": "#475569",
        "dim": "#64748B",
        "dot": "#CBD5E1",
        "accent": "#0284C7",
        "accent2": "#4F46E5",
        "green": "#059669",
        "amber": "#D97706",
        "purple": "#7C3AED",
        "rose": "#E11D48",
        "levels": {
            "NONE": "#EBEDF0",
            "FIRST_QUARTILE": "#9BE9A8",
            "SECOND_QUARTILE": "#40C463",
            "THIRD_QUARTILE": "#30A14E",
            "FOURTH_QUARTILE": "#216E39",
        },
        "cell_stroke": "#DCE1E7",
        "snake": ["#0284C7", "#0EA5E9", "#0D9488", "#059669", "#2563EB", "#4F46E5", "#7C3AED", "#6366F1"],
        "eye": "#FFFFFF",
        "scan": "#0284C7",
        "scan_op": "0.025",
    },
}

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', 'Noto Sans SC', sans-serif"
FONT_MONO = "ui-monospace, 'SFMono-Regular', 'JetBrains Mono', Menlo, Consolas, monospace"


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
    max_day = max((d["contributionCount"] for d in days), default=0)
    best = cur = 0
    for d in days:
        if d["contributionCount"] > 0:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    weekly_totals = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks[-26:]]

    # 近 12 个月聚合柱状图
    month_map: dict[str, int] = defaultdict(int)
    for d in days:
        month_map[d["date"][:7]] += d["contributionCount"]
    months_sorted = sorted(month_map.items())[-12:]

    pub_repos = user["repositories"]["totalCount"]
    releases = sum(n["releases"]["totalCount"] for n in user["repositories"]["nodes"])
    since_year = user["createdAt"][:4]
    return {
        "weeks": weeks,
        "total": total,
        "active_days": active_days,
        "max_day": max_day,
        "longest_streak": best,
        "weekly_totals": weekly_totals,
        "months": months_sorted,
        "pub_repos": pub_repos,
        "releases": releases,
        "since_year": since_year,
    }


def render_terminal(theme: str, s: dict) -> str:
    t = THEMES[theme]
    logo = [
        "000011111",
        "000000110",
        "000000110",
        "000000110",
        "000000110",
        "110000110",
        "110000110",
        "011111100",
        "001111000",
    ]
    px = []
    ox, oy, sz, gap = 64, 72, 12, 3
    for r, row in enumerate(logo):
        for c, ch in enumerate(row):
            x = ox + c * (sz + gap)
            y = oy + r * (sz + gap)
            if ch == "1":
                color = t["accent"] if r < 3 else (t["accent2"] if r < 6 else t["green"])
                cls = ' class="tw"' if (r, c) in ((0, 8), (5, 0), (7, 4)) else ""
                px.append(f'<rect x="{x}" y="{y}" width="{sz}" height="{sz}" rx="2.6" fill="{color}"{cls}/>')
            else:
                px.append(f'<rect x="{x}" y="{y}" width="{sz}" height="{sz}" rx="2.6" fill="{t["border_sub"]}" opacity="0.5"/>')
    swatches = [t["dim"], t["rose"], t["green"], t["amber"], t["accent"], t["purple"], t["accent2"], t["text_sub"]]
    sw_svg = "".join(f'<rect x="{278 + i * 24}" y="206" width="18" height="9" rx="2" fill="{c}"/>' for i, c in enumerate(swatches))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="248" viewBox="0 0 1200 248" fill="none" role="img" aria-label="johnson-0908">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1200" y2="248" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['bg']}"/>
      <stop offset="100%" stop-color="{t['bg2']}"/>
    </linearGradient>
    <linearGradient id="scan" x1="0" y1="0" x2="0" y2="40" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['scan']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['scan']}" stop-opacity="{t['scan_op']}"/>
      <stop offset="100%" stop-color="{t['scan']}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="12" cy="12" r="0.8" fill="{t['dot']}" fill-opacity="0.5"/>
    </pattern>
    <clipPath id="clip"><rect x="1" y="1" width="1198" height="246" rx="14"/></clipPath>
    <clipPath id="wc"><rect x="850" y="96" width="292" height="58" rx="6"/></clipPath>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
      @keyframes scanY {{ 0% {{ transform: translateY(-48px); }} 100% {{ transform: translateY(260px); }} }}
      @keyframes scroll {{ 0% {{ transform: translateX(0); }} 100% {{ transform: translateX(-144px); }} }}
      @keyframes tw {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.4; }} }}
      @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      .sc {{ animation: scanY 8s linear infinite; }}
      .wa {{ animation: scroll 4s linear infinite; }}
      .wb {{ animation: scroll 6s linear infinite; }}
      .tw {{ animation: tw 3s ease-in-out infinite; }}
      .cur {{ animation: blink 1s steps(1) infinite; }}
      @media (prefers-reduced-motion: reduce) {{ .sc, .wa, .wb, .tw, .cur {{ animation: none; }} }}
    </style>
  </defs>

  <g clip-path="url(#clip)">
    <rect x="1" y="1" width="1198" height="246" fill="url(#bg)"/>
    <rect x="1" y="34" width="1198" height="213" fill="url(#dots)"/>

    <!-- 顶栏 -->
    <rect x="1" y="1" width="1198" height="33" fill="{t['bar']}"/>
    <line x1="1" y1="34" x2="1199" y2="34" stroke="{t['border']}" stroke-width="1"/>
    <circle cx="22" cy="17.5" r="4.8" fill="{t['border']}"/>
    <circle cx="38" cy="17.5" r="4.8" fill="{t['border']}"/>
    <circle cx="54" cy="17.5" r="4.8" fill="{t['border']}"/>
    <text x="600" y="21" text-anchor="middle" class="mono" font-size="11.5" fill="{t['muted']}">johnson@shenzhen:~</text>
    <text x="1178" y="21" text-anchor="end" class="mono" font-size="10.5" fill="{t['dim']}">zsh</text>

    <!-- 点阵 J -->
    <rect x="40" y="56" width="180" height="164" rx="11" fill="{t['panel']}" stroke="{t['border']}" stroke-width="1"/>
    <g>{"".join(px)}</g>

    <!-- Neofetch 字段 -->
    <text x="278" y="76" class="mono" font-size="14.5" font-weight="700" fill="{t['accent']}">johnson<tspan fill="{t['dim']}">@</tspan><tspan fill="{t['green']}">shenzhen</tspan><tspan fill="{t['accent']}" class="cur"> _</tspan></text>
    <line x1="278" y1="86" x2="520" y2="86" stroke="{t['border']}" stroke-width="1"/>

    <text x="278" y="112" class="sans" font-size="13" fill="{t['dim']}">名称</text>
    <text x="336" y="112" class="sans" font-size="13" fill="{t['text']}">Johnson · JiangYongSheng</text>

    <text x="278" y="137" class="sans" font-size="13" fill="{t['dim']}">位置</text>
    <text x="336" y="137" class="sans" font-size="13" fill="{t['text_sub']}">深圳 · UTC+8</text>

    <text x="278" y="162" class="sans" font-size="13" fill="{t['dim']}">方向</text>
    <text x="336" y="162" class="sans" font-size="13" fill="{t['text_sub']}">全栈 · 桌面 · AI</text>

    <text x="278" y="187" class="sans" font-size="13" fill="{t['dim']}">邮箱</text>
    <text x="336" y="187" class="mono" font-size="12.2" fill="{t['text_sub']}">johnson@eoait.com</text>

    {sw_svg}

    <!-- 右侧示波器 + 纯指标 -->
    <rect x="832" y="56" width="328" height="164" rx="11" fill="{t['panel']}" stroke="{t['border']}" stroke-width="1"/>
    <circle cx="851" cy="76" r="3.4" fill="{t['green']}"/>
    <text x="862" y="80" class="sans" font-size="11.5" font-weight="600" fill="{t['muted']}">活跃监控</text>
    <text x="1142" y="80" text-anchor="end" class="mono" font-size="10.5" fill="{t['dim']}">{s['since_year']} —</text>

    <rect x="849" y="94" width="294" height="62" rx="7" fill="{t['bg']}" stroke="{t['border_sub']}" stroke-width="1"/>
    <line x1="849" y1="125" x2="1143" y2="125" stroke="{t['border_sub']}" stroke-width="0.8" stroke-dasharray="3 3"/>
    <g clip-path="url(#wc)">
      <path class="wb" d="M 849 125 Q 867 110 885 125 T 921 125 T 957 125 T 993 125 T 1029 125 T 1065 125 T 1101 125 T 1137 125 T 1173 125 T 1209 125 T 1245 125 T 1281 125" stroke="{t['accent2']}" stroke-width="1.2" stroke-opacity="0.4" fill="none"/>
      <path class="wa" d="M 849 125 L 873 125 L 882 125 L 890 112 L 898 138 L 906 104 L 914 134 L 922 125 L 952 125 L 966 125 L 976 116 L 984 132 L 993 125 L 1017 125 L 1026 125 L 1034 112 L 1042 138 L 1050 104 L 1058 134 L 1066 125 L 1096 125 L 1110 125 L 1120 116 L 1128 132 L 1137 125 L 1161 125 L 1170 125 L 1178 112 L 1186 138 L 1194 104 L 1202 134 L 1210 125 L 1240 125 L 1254 125 L 1264 116 L 1272 132 L 1281 125" stroke="{t['green']}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
    </g>

    <text x="852" y="182" class="sans" font-size="11" fill="{t['dim']}">年提交</text>
    <text x="852" y="203" class="mono" font-size="16" font-weight="700" fill="{t['text']}">{s['total']}</text>

    <text x="958" y="182" class="sans" font-size="11" fill="{t['dim']}">发布</text>
    <text x="958" y="203" class="mono" font-size="16" font-weight="700" fill="{t['accent']}">{s['releases']}</text>

    <text x="1058" y="182" class="sans" font-size="11" fill="{t['dim']}">公开仓</text>
    <text x="1058" y="203" class="mono" font-size="16" font-weight="700" fill="{t['green']}">{s['pub_repos']}</text>

    <rect x="1" y="34" width="1198" height="40" fill="url(#scan)" class="sc"/>
  </g>

  <rect x="1" y="1" width="1198" height="246" rx="14" stroke="{t['border']}" stroke-width="1.2"/>
</svg>
'''


def build_snake_route(cols: int, rows: int) -> list[tuple[int, int]]:
    path: list[tuple[int, int]] = []
    y = 1
    for x in range(0, cols):
        path.append((x, y))
        if x % 5 == 2 and x < cols - 2:
            target = 5 if y == 1 else 1
            step = 1 if target > y else -1
            while y != target:
                y += step
                path.append((x, y))
    while y < rows - 1:
        y += 1
        path.append((cols - 1, y))
    for x in range(cols - 2, -1, -1):
        if x % 11 == 5:
            path.append((x, rows - 1))
            path.append((x, rows - 2))
            path.append((x, rows - 3))
            path.append((x, rows - 2))
        path.append((x, rows - 1))
    for yy in range(rows - 2, 0, -1):
        path.append((0, yy))
    return path


def render_snake(theme: str, s: dict) -> str:
    t = THEMES[theme]
    weeks = s["weeks"]
    cols = len(weeks)
    cell, gap = 15, 5
    step = cell + gap
    grid_w = cols * step - gap
    ox = (1200 - grid_w) // 2 + 10
    oy = 46

    route = build_snake_route(cols, 7)
    n_steps = len(route)
    dur = 26.0
    visit: dict[tuple[int, int], float] = {}
    for idx, pos in enumerate(route):
        if pos not in visit:
            visit[pos] = idx / n_steps

    cells = []
    for c, week in enumerate(weeks):
        for r, day in enumerate(week["contributionDays"]):
            if r >= 7:
                continue
            lvl = day["contributionLevel"]
            fill = t["levels"].get(lvl, t["levels"]["NONE"])
            x, y = ox + c * step, oy + r * step
            if lvl != "NONE" and (c, r) in visit:
                vt = visit[(c, r)]
                t1 = max(0.001, vt - 0.005)
                t2 = min(0.96, vt + 0.006)
                t3 = min(0.992, t2 + 0.22)
                t4 = min(0.999, t3 + 0.06)
                empty = t["levels"]["NONE"]
                cells.append(
                    f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{fill}" stroke="{t["cell_stroke"]}" stroke-width="0.6">'
                    f'<animate attributeName="fill" dur="{dur:.1f}s" repeatCount="indefinite" '
                    f'values="{fill};{fill};{empty};{empty};{fill};{fill}" '
                    f'keyTimes="0;{t1:.4f};{t2:.4f};{t3:.4f};{t4:.4f};1"/></rect>'
                )
            else:
                cells.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{fill}" stroke="{t["cell_stroke"]}" stroke-width="0.6"/>')

    snake_els = []
    sc = t["snake"]
    for seg in range(len(sc) - 1, -1, -1):
        pad = 0 if seg == 0 else (1 if seg < 4 else (2 if seg < 6 else 3))
        sz = cell - pad * 2
        xs = ";".join(str(ox + route[(i - seg) % n_steps][0] * step + pad) for i in range(n_steps + 1))
        ys = ";".join(str(oy + route[(i - seg) % n_steps][1] * step + pad) for i in range(n_steps + 1))
        op = 1.0 if seg == 0 else max(0.45, 0.96 - seg * 0.07)
        snake_els.append(
            f'<rect width="{sz}" height="{sz}" rx="{4 if seg == 0 else 3}" fill="{sc[seg]}" opacity="{op:.2f}">'
            f'<animate attributeName="x" values="{xs}" dur="{dur:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{ys}" dur="{dur:.1f}s" repeatCount="indefinite"/></rect>'
        )

    ex1 = ";".join(str(ox + route[i % n_steps][0] * step + 4) for i in range(n_steps + 1))
    ex2 = ";".join(str(ox + route[i % n_steps][0] * step + 9) for i in range(n_steps + 1))
    ey = ";".join(str(oy + route[i % n_steps][1] * step + 5) for i in range(n_steps + 1))
    for ex in (ex1, ex2):
        snake_els.append(
            f'<rect width="2.4" height="2.4" rx="1" fill="{t["eye"]}">'
            f'<animate attributeName="x" values="{ex}" dur="{dur:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{ey}" dur="{dur:.1f}s" repeatCount="indefinite"/></rect>'
        )

    lkeys = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
    legend = "".join(
        f'<rect x="{1078 + i * 15}" y="12" width="10" height="10" rx="2.2" fill="{t["levels"][k]}" stroke="{t["cell_stroke"]}" stroke-width="0.6"/>'
        for i, k in enumerate(lkeys)
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="196" viewBox="0 0 1200 196" fill="none" role="img" aria-label="提交热力图">
  <defs>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
    </style>
  </defs>
  <rect x="1" y="1" width="1198" height="194" rx="14" fill="{t['panel']}" stroke="{t['border']}" stroke-width="1.2"/>
  <path d="M 1 15 Q 1 1 15 1 L 1185 1 Q 1199 1 1199 15 L 1199 34 L 1 34 Z" fill="{t['bar']}"/>
  <line x1="1" y1="34" x2="1199" y2="34" stroke="{t['border_sub']}" stroke-width="1"/>
  <circle cx="20" cy="17" r="3.2" fill="{t['green']}"/>
  <text x="31" y="21" class="sans" font-size="11.5" font-weight="600" fill="{t['text']}">提交热力图</text>
  <text x="1032" y="21" text-anchor="end" class="mono" font-size="11" fill="{t['dim']}">{s['total']} / {s['active_days']}d</text>
  <text x="1070" y="21" text-anchor="end" class="sans" font-size="10" fill="{t['dim']}">少</text>
  {legend}
  <text x="1158" y="21" class="sans" font-size="10" fill="{t['dim']}">多</text>
  <text x="{ox - 12}" y="{oy + 1 * step + 11}" text-anchor="end" class="sans" font-size="10" fill="{t['dim']}">一</text>
  <text x="{ox - 12}" y="{oy + 3 * step + 11}" text-anchor="end" class="sans" font-size="10" fill="{t['dim']}">三</text>
  <text x="{ox - 12}" y="{oy + 5 * step + 11}" text-anchor="end" class="sans" font-size="10" fill="{t['dim']}">五</text>
  <g>{"".join(cells)}</g>
  <g>{"".join(snake_els)}</g>
</svg>
'''


def render_panel(theme: str, s: dict) -> str:
    t = THEMES[theme]
    # 01: 近 26 周折线
    wt = s["weekly_totals"] or [0] * 26
    max_w = max(wt) if max(wt) > 0 else 1
    gx, gy, gw, gh = 22, 110, 344, 52
    pts = [f"{gx + (i / max(1, len(wt) - 1)) * gw:.1f},{gy + gh - (v / max_w) * (gh - 8) - 2:.1f}" for i, v in enumerate(wt)]
    poly = " ".join(pts)
    area = f"{gx},{gy + gh} {poly} {gx + gw},{gy + gh}"

    # 02: 常用语言分段条
    langs = [
        ("TypeScript / Vue", 14, t["accent"]),
        ("Go", 13, t["green"]),
        ("Python", 10, t["amber"]),
        ("Rust / Tauri", 8, t["accent2"]),
        ("C# / Java", 7, t["purple"]),
    ]
    lrows = []
    for i, (name, filled, col) in enumerate(langs):
        y = 66 + i * 24
        blks = "".join(
            f'<rect x="{560 + b * 12}" y="{y - 9}" width="8.5" height="9.5" rx="1.8" fill="{col if b < filled else t["border_sub"]}" opacity="{"0.92" if b < filled else "0.55"}"/>'
            for b in range(18)
        )
        lrows.append(f'<text x="426" y="{y}" class="mono" font-size="11.5" fill="{t["text_sub"]}">{name}</text>{blks}')

    # 03: 近 12 个月真实柱状图
    months = s["months"]
    max_m = max((v for _, v in months), default=1) or 1
    bars = []
    bx0, by_base, bw, bgap, max_h = 834, 152, 20, 9, 86
    for i, (ym, val) in enumerate(months):
        bx = bx0 + i * (bw + bgap)
        bh = max(4, (val / max_m) * max_h) if val > 0 else 3
        by = by_base - bh
        col = t["accent"] if val == max_m and val > 0 else (t["green"] if val > 0 else t["border_sub"])
        op = "0.95" if val > 0 else "0.5"
        m_lbl = str(int(ym[5:7]))
        bars.append(f'<rect x="{bx}" y="{by:.1f}" width="{bw}" height="{bh:.1f}" rx="3.5" fill="{col}" opacity="{op}"/>')
        if val > 0:
            bars.append(f'<text x="{bx + bw / 2:.1f}" y="{by - 4:.1f}" text-anchor="middle" class="mono" font-size="9" fill="{t["dim"]}">{val}</text>')
        bars.append(f'<text x="{bx + bw / 2:.1f}" y="168" text-anchor="middle" class="mono" font-size="9.5" fill="{t["dim"]}">{m_lbl}</text>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="184" viewBox="0 0 1200 184" fill="none" role="img" aria-label="统计面板">
  <defs>
    <linearGradient id="ag" x1="0" y1="110" x2="0" y2="164" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['green']}" stop-opacity="0.24"/>
      <stop offset="100%" stop-color="{t['green']}" stop-opacity="0"/>
    </linearGradient>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
    </style>
  </defs>

  <!-- 01 趋势 -->
  <rect x="1" y="1" width="388" height="182" rx="14" fill="{t['panel']}" stroke="{t['border']}" stroke-width="1.2"/>
  <path d="M 1 15 Q 1 1 15 1 L 375 1 Q 389 1 389 15 L 389 34 L 1 34 Z" fill="{t['bar']}"/>
  <line x1="1" y1="34" x2="389" y2="34" stroke="{t['border_sub']}" stroke-width="1"/>
  <text x="20" y="21" class="sans" font-size="11.5" font-weight="600" fill="{t['text']}">周趋势</text>
  <text x="369" y="21" text-anchor="end" class="mono" font-size="10.5" fill="{t['dim']}">26w</text>

  <text x="24" y="67" class="mono" font-size="21" font-weight="700" fill="{t['text']}">{s['total']}</text>
  <text x="24" y="83" class="sans" font-size="10.5" fill="{t['dim']}">提交</text>
  <text x="118" y="67" class="mono" font-size="21" font-weight="700" fill="{t['accent']}">{s['releases']}</text>
  <text x="118" y="83" class="sans" font-size="10.5" fill="{t['dim']}">发布</text>
  <text x="206" y="67" class="mono" font-size="21" font-weight="700" fill="{t['green']}">{s['longest_streak']}d</text>
  <text x="206" y="83" class="sans" font-size="10.5" fill="{t['dim']}">连击</text>
  <text x="296" y="67" class="mono" font-size="21" font-weight="700" fill="{t['purple']}">{s['max_day']}</text>
  <text x="296" y="83" class="sans" font-size="10.5" fill="{t['dim']}">峰值</text>

  <rect x="20" y="102" width="348" height="64" rx="7" fill="{t['bg']}" stroke="{t['border_sub']}" stroke-width="1"/>
  <polygon points="{area}" fill="url(#ag)"/>
  <polyline points="{poly}" fill="none" stroke="{t['green']}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>

  <!-- 02 语言 -->
  <rect x="406" y="1" width="388" height="182" rx="14" fill="{t['panel']}" stroke="{t['border']}" stroke-width="1.2"/>
  <path d="M 406 15 Q 406 1 420 1 L 780 1 Q 794 1 794 15 L 794 34 L 406 34 Z" fill="{t['bar']}"/>
  <line x1="406" y1="34" x2="794" y2="34" stroke="{t['border_sub']}" stroke-width="1"/>
  <text x="425" y="21" class="sans" font-size="11.5" font-weight="600" fill="{t['text']}">常用语言</text>
  {"".join(lrows)}

  <!-- 03 月度分布 -->
  <rect x="811" y="1" width="388" height="182" rx="14" fill="{t['panel']}" stroke="{t['border']}" stroke-width="1.2"/>
  <path d="M 811 15 Q 811 1 825 1 L 1185 1 Q 1199 1 1199 15 L 1199 34 L 811 34 Z" fill="{t['bar']}"/>
  <line x1="811" y1="34" x2="1199" y2="34" stroke="{t['border_sub']}" stroke-width="1"/>
  <text x="830" y="21" class="sans" font-size="11.5" font-weight="600" fill="{t['text']}">月度分布</text>
  <text x="1179" y="21" text-anchor="end" class="mono" font-size="10.5" fill="{t['dim']}">12m</text>
  <line x1="830" y1="152" x2="1180" y2="152" stroke="{t['border_sub']}" stroke-width="1"/>
  {"".join(bars)}
</svg>
'''


def render_stack(theme: str) -> str:
    t = THEMES[theme]
    cols = [
        ("后端", t["accent"], [
            [("Go", 46), ("Python", 70), ("Rust", 58)],
            [("MySQL", 66), ("Redis", 62), ("Kafka", 62)],
            [("REST API", 84), ("RBAC / 2FA", 92)],
        ]),
        ("前端", t["accent2"], [
            [("TypeScript", 96), ("Vue 3", 64), ("Nuxt", 58)],
            [("Vite", 54), ("Ant Design Vue", 124)],
            [("HTML / CSS", 96)],
        ]),
        ("客户端", t["green"], [
            [("Tauri", 64), ("C#", 46), ("VB.NET", 72)],
            [(".NET / WPF", 92), ("Java / Fabric", 110)],
            [("OTA", 54), ("Win / macOS", 96)],
        ]),
        ("工具", t["purple"], [
            [("Docker", 72), ("Nginx", 66), ("Linux", 66)],
            [("GitHub Actions", 120), ("1Panel", 68)],
            [("AI 工具链", 84)],
        ]),
    ]
    cards = []
    for i, (title, col, rows) in enumerate(cols):
        x = 1 + i * 304
        chips = []
        for r, row in enumerate(rows):
            cx, cy = x + 19, 64 + r * 33
            for label, w in row:
                chips.append(
                    f'<rect x="{cx}" y="{cy}" width="{w}" height="25" rx="6" fill="{t["chip"]}" stroke="{t["border"]}" stroke-width="1"/>'
                    f'<text x="{cx + w / 2:.1f}" y="{cy + 16.5}" text-anchor="middle" class="ct">{label}</text>'
                )
                cx += w + 8
        cards.append(
            f'<rect x="{x}" y="1" width="286" height="172" rx="14" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1.2"/>'
            f'<circle cx="{x + 24}" cy="29" r="3.5" fill="{col}"/>'
            f'<text x="{x + 36}" y="33.5" class="sans" font-size="14" font-weight="650" fill="{t["text"]}">{title}</text>'
            f'<line x1="{x + 19}" y1="49" x2="{x + 267}" y2="49" stroke="{t["border_sub"]}" stroke-width="1"/>'
            + "".join(chips)
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="174" viewBox="0 0 1200 174" fill="none" role="img" aria-label="技术栈">
  <defs>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .ct {{ font-family: {FONT_MONO}, {FONT_SANS}; font-size: 11px; fill: {t['text_sub']}; font-weight: 500; }}
    </style>
  </defs>
  {"".join(cards)}
</svg>
'''


def render_footer(theme: str) -> str:
    t = THEMES[theme]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="32" viewBox="0 0 1200 32" fill="none" role="img" aria-label="页脚">
  <defs>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
    </style>
  </defs>
  <line x1="0" y1="6" x2="1200" y2="6" stroke="{t['border_sub']}" stroke-width="1"/>
  <text x="2" y="25" class="sans" font-size="11" fill="{t['dim']}">深圳 · UTC+8</text>
  <text x="600" y="25" text-anchor="middle" class="mono" font-size="11" fill="{t['dim']}">johnson-0908.github.io</text>
  <text x="1198" y="25" text-anchor="end" class="mono" font-size="11" fill="{t['dim']}">@johnson-0908</text>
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
        (ASSETS / f"term-v4-{theme}.svg").write_text(render_terminal(theme, stats), encoding="utf-8")
        (ASSETS / f"snake-v4-{theme}.svg").write_text(render_snake(theme, stats), encoding="utf-8")
        (ASSETS / f"panel-v4-{theme}.svg").write_text(render_panel(theme, stats), encoding="utf-8")
        (ASSETS / f"stack-v4-{theme}.svg").write_text(render_stack(theme), encoding="utf-8")
        (ASSETS / f"footer-v4-{theme}.svg").write_text(render_footer(theme), encoding="utf-8")

    print(f"OK total={stats['total']} active={stats['active_days']} max={stats['max_day']} streak={stats['longest_streak']} months={len(stats['months'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
