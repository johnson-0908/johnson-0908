#!/usr/bin/env python3
"""生成 GitHub Profile README 的极客风明暗双主题动态 SVG 小组件。

支持两种数据源：
1. 本地快照 JSON：`python scripts/update_metrics.py --input path/to/contrib.json`
2. GitHub GraphQL API（GitHub Actions 每周定时自动刷新）
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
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
        "bg": "#0B0F17",
        "bg2": "#0F1624",
        "bar": "#111827",
        "panel": "#0D1320",
        "chip": "#141D30",
        "border": "#222D40",
        "border_sub": "#1A2334",
        "text": "#F1F5F9",
        "text_sub": "#CBD5E1",
        "muted": "#94A3B8",
        "dim": "#64748B",
        "dot": "#273449",
        "accent": "#38BDF8",
        "accent2": "#818CF8",
        "green": "#34D399",
        "amber": "#FBBF24",
        "purple": "#A78BFA",
        "rose": "#FB7185",
        "levels": {
            "NONE": "#151D2B",
            "FIRST_QUARTILE": "#0E4429",
            "SECOND_QUARTILE": "#006D32",
            "THIRD_QUARTILE": "#26A641",
            "FOURTH_QUARTILE": "#39D353",
        },
        "cell_stroke": "#1C2536",
        "snake": ["#38BDF8", "#22D3EE", "#2DD4BF", "#34D399", "#60A5FA", "#818CF8", "#A78BFA", "#6366F1"],
        "eye": "#080B12",
        "cat_body": "#E2E8F0",
        "cat_shade": "#94A3B8",
        "cat_ear": "#FB7185",
        "laptop": "#334155",
        "screen": "#0F172A",
        "scan": "#38BDF8",
        "scan_op": "0.045",
        "status_fg": "#080B12",
    },
    "light": {
        "bg": "#FFFFFF",
        "bg2": "#F8FAFC",
        "bar": "#F1F5F9",
        "panel": "#F8FAFC",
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
        "cat_body": "#334155",
        "cat_shade": "#1E293B",
        "cat_ear": "#F43F5E",
        "laptop": "#64748B",
        "screen": "#0F172A",
        "scan": "#0284C7",
        "scan_op": "0.03",
        "status_fg": "#FFFFFF",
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
            "User-Agent": "johnson-0908-geek-profile",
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
        "pub_repos": pub_repos,
        "releases": releases,
        "since_year": since_year,
    }


def render_terminal(theme: str, s: dict) -> str:
    t = THEMES[theme]
    # 像素风 J 徽章（9x9 点阵）
    logo_grid = [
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
    px_rects = []
    ox, oy, sz, gap = 64, 102, 13, 3
    for r, row in enumerate(logo_grid):
        for c, ch in enumerate(row):
            x = ox + c * (sz + gap)
            y = oy + r * (sz + gap)
            if ch == "1":
                color = t["accent"] if r < 3 else (t["accent2"] if r < 6 else t["green"])
                cls = ""
                if (r, c) in ((0, 8), (5, 0), (7, 4)):
                    cls = ' class="px-twinkle"'
                px_rects.append(f'<rect x="{x}" y="{y}" width="{sz}" height="{sz}" rx="3" fill="{color}"{cls}/>')
            else:
                px_rects.append(f'<rect x="{x}" y="{y}" width="{sz}" height="{sz}" rx="3" fill="{t["border_sub"]}" opacity="0.48"/>')
    pixel_logo = "\n      ".join(px_rects)

    swatches = [t["dim"], t["rose"], t["green"], t["amber"], t["accent"], t["purple"], t["accent2"], t["text_sub"]]
    swatch_svg = "\n    ".join(
        f'<rect x="{286 + i * 26}" y="236" width="20" height="11" rx="2.5" fill="{col}"/>'
        for i, col in enumerate(swatches)
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="304" viewBox="0 0 1200 304" fill="none" role="img" aria-label="Johnson 极客终端主页">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1200" y2="304" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['bg']}"/>
      <stop offset="100%" stop-color="{t['bg2']}"/>
    </linearGradient>
    <linearGradient id="scanGrad" x1="0" y1="0" x2="0" y2="48" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['scan']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['scan']}" stop-opacity="{t['scan_op']}"/>
      <stop offset="100%" stop-color="{t['scan']}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="12" cy="12" r="0.85" fill="{t['dot']}" fill-opacity="0.55"/>
    </pattern>
    <clipPath id="winClip"><rect x="1" y="1" width="1198" height="302" rx="16"/></clipPath>
    <clipPath id="waveClip"><rect x="852" y="128" width="286" height="54" rx="6"/></clipPath>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
      @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      @keyframes scanDown {{ 0% {{ transform: translateY(-56px); }} 100% {{ transform: translateY(316px); }} }}
      @keyframes waveScroll {{ 0% {{ transform: translateX(0px); }} 100% {{ transform: translateX(-144px); }} }}
      @keyframes pulse {{ 0%, 100% {{ opacity: 0.4; }} 50% {{ opacity: 1; }} }}
      @keyframes twinkle {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.42; }} }}
      .cur {{ animation: blink 1s steps(1) infinite; }}
      .scan {{ animation: scanDown 7.5s linear infinite; }}
      .wave-a {{ animation: waveScroll 3.8s linear infinite; }}
      .wave-b {{ animation: waveScroll 5.6s linear infinite; }}
      .led {{ animation: pulse 2.2s ease-in-out infinite; }}
      .px-twinkle {{ animation: twinkle 2.8s ease-in-out infinite; }}
      @media (prefers-reduced-motion: reduce) {{
        .cur, .scan, .wave-a, .wave-b, .led, .px-twinkle {{ animation: none; }}
      }}
    </style>
  </defs>

  <g clip-path="url(#winClip)">
    <rect x="1" y="1" width="1198" height="302" fill="url(#bg)"/>
    <rect x="1" y="38" width="1198" height="265" fill="url(#dots)"/>

    <!-- 终端标题栏 -->
    <rect x="1" y="1" width="1198" height="37" fill="{t['bar']}"/>
    <line x1="1" y1="38" x2="1199" y2="38" stroke="{t['border']}" stroke-width="1"/>
    <circle cx="24" cy="19.5" r="5.5" fill="#EF4444" opacity="0.82"/>
    <circle cx="43" cy="19.5" r="5.5" fill="#F59E0B" opacity="0.82"/>
    <circle cx="62" cy="19.5" r="5.5" fill="#10B981" opacity="0.82"/>
    <text x="600" y="23.5" text-anchor="middle" class="mono" font-size="11.5" fill="{t['muted']}">johnson@shenzhen: ~ — zsh</text>
    <text x="1176" y="23.5" text-anchor="end" class="mono" font-size="10.5" fill="{t['dim']}">tty01 · utf-8</text>

    <!-- 顶部执行命令 -->
    <text x="36" y="70" class="mono" font-size="13" fill="{t['green']}">➜</text>
    <text x="56" y="70" class="mono" font-size="13" fill="{t['accent']}">~</text>
    <text x="76" y="70" class="mono" font-size="13" fill="{t['text']}">neofetch --zh</text>
    <text x="192" y="70" class="sans" font-size="11.5" fill="{t['dim']}"># 点击可跳转独立互动主页</text>

    <!-- 左侧像素徽章框 -->
    <rect x="40" y="86" width="190" height="172" rx="12" fill="{t['panel']}" stroke="{t['border']}" stroke-width="1"/>
    <g>
      {pixel_logo}
    </g>

    <!-- 中间 Neofetch 信息 -->
    <text x="286" y="102" class="mono" font-size="14.5" font-weight="700" fill="{t['accent']}">johnson<tspan fill="{t['dim']}">@</tspan><tspan fill="{t['green']}">shenzhen</tspan></text>
    <line x1="286" y1="112" x2="546" y2="112" stroke="{t['border']}" stroke-width="1" stroke-dasharray="4 3"/>

    <text x="286" y="135" class="sans" font-size="13" font-weight="600" fill="{t['accent']}">称呼</text>
    <text x="348" y="135" class="sans" font-size="13" fill="{t['text']}">Johnson（JiangYongSheng）</text>

    <text x="286" y="159" class="sans" font-size="13" font-weight="600" fill="{t['accent']}">坐标</text>
    <text x="348" y="159" class="sans" font-size="13" fill="{t['text_sub']}">广东 · 深圳（UTC+8）</text>

    <text x="286" y="183" class="sans" font-size="13" font-weight="600" fill="{t['accent']}">日常</text>
    <text x="348" y="183" class="sans" font-size="13" fill="{t['text_sub']}">写全栈 Web、造桌面小工具、折腾 AI</text>

    <text x="286" y="207" class="sans" font-size="13" font-weight="600" fill="{t['accent']}">栈</text>
    <text x="348" y="207" class="mono" font-size="12.2" fill="{t['text_sub']}">Go · TS · Vue 3 · Python · Rust · Tauri</text>

    <!-- Neofetch 8 色块 -->
    {swatch_svg}

    <!-- 右侧实时示波器 / 系统小仪表 -->
    <rect x="832" y="86" width="328" height="172" rx="12" fill="{t['panel']}" stroke="{t['border']}" stroke-width="1"/>
    <circle cx="852" cy="107" r="3.8" fill="{t['green']}" class="led"/>
    <text x="864" y="111" class="sans" font-size="12" font-weight="600" fill="{t['text']}">系统监测 · 在线写代码中</text>
    <text x="1140" y="111" text-anchor="end" class="mono" font-size="10.5" fill="{t['dim']}">UP {s['since_year']}~</text>

    <!-- 示波器波形窗口 -->
    <rect x="850" y="126" width="290" height="58" rx="7" fill="{t['bg']}" stroke="{t['border_sub']}" stroke-width="1"/>
    <line x1="850" y1="155" x2="1140" y2="155" stroke="{t['border_sub']}" stroke-width="0.8" stroke-dasharray="3 3"/>
    <g clip-path="url(#waveClip)">
      <path class="wave-b" d="M 850 156 Q 868 140 886 156 T 922 156 T 958 156 T 994 156 T 1030 156 T 1066 156 T 1102 156 T 1138 156 T 1174 156 T 1210 156 T 1246 156 T 1282 156" stroke="{t['accent2']}" stroke-width="1.3" stroke-opacity="0.45" fill="none"/>
      <path class="wave-a" d="M 850 155 L 872 155 L 882 155 L 890 142 L 898 168 L 906 134 L 914 164 L 922 155 L 950 155 L 966 155 L 976 146 L 984 162 L 994 155 L 1016 155 L 1026 155 L 1034 142 L 1042 168 L 1050 134 L 1058 164 L 1066 155 L 1094 155 L 1110 155 L 1120 146 L 1128 162 L 1138 155 L 1160 155 L 1170 155 L 1178 142 L 1186 168 L 1194 134 L 1202 164 L 1210 155 L 1238 155 L 1254 155 L 1264 146 L 1272 162 L 1282 155" stroke="{t['green']}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
    </g>

    <!-- 仪表底行指标 -->
    <text x="852" y="210" class="sans" font-size="11.5" fill="{t['dim']}">近一年提交</text>
    <text x="852" y="232" class="mono" font-size="16" font-weight="700" fill="{t['text']}">{s['total']}</text>

    <text x="954" y="210" class="sans" font-size="11.5" fill="{t['dim']}">公开版本</text>
    <text x="954" y="232" class="mono" font-size="16" font-weight="700" fill="{t['accent']}">{s['releases']}</text>

    <text x="1048" y="210" class="sans" font-size="11.5" fill="{t['dim']}">咖啡续航</text>
    <text x="1048" y="232" class="mono" font-size="16" font-weight="700" fill="{t['amber']}">92%</text>

    <!-- 底部提示符 -->
    <line x1="20" y1="268" x2="1180" y2="268" stroke="{t['border_sub']}" stroke-width="1"/>
    <text x="36" y="289" class="mono" font-size="12.5" fill="{t['green']}">➜</text>
    <text x="54" y="289" class="mono" font-size="12.5" fill="{t['accent']}">~</text>
    <text x="72" y="289" class="sans" font-size="12.5" fill="{t['muted']}">echo "欢迎路过，普通开发者的小空间，点这张卡片可以去玩互动版主页" <tspan class="mono cur" fill="{t['accent']}">█</tspan></text>

    <!-- CRT 轻量扫描光带 -->
    <rect x="1" y="38" width="1198" height="48" fill="url(#scanGrad)" class="scan"/>
  </g>

  <rect x="1" y="1" width="1198" height="302" rx="16" stroke="{t['border']}" stroke-width="1.2"/>
</svg>
'''


def build_snake_route(cols: int, rows: int) -> list[tuple[int, int]]:
    """构造一条贯穿 53×7 热力图的平滑循环巡航路线（覆盖高活跃行与回环）。"""
    path: list[tuple[int, int]] = []
    # 从左到右在行 1/2/3/4/5 之间走之字形小波浪，覆盖大部分真实提交点
    y = 1
    for x in range(0, cols):
        path.append((x, y))
        if x % 5 == 2 and x < cols - 2:
            target = 5 if y == 1 else 1
            step = 1 if target > y else -1
            while y != target:
                y += step
                path.append((x, y))
    # 沿底边/顶边绕回起点闭合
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
    rows = 7
    cell = 15
    gap = 5
    step = cell + gap
    grid_w = cols * step - gap
    ox = (1200 - grid_w) // 2 + 10
    oy = 48

    route = build_snake_route(cols, rows)
    n_steps = len(route)
    dur = 26.0

    # 记录每个格子被蛇头首次经过的归一化时间（用于吃掉再慢慢长回来）
    visit_time: dict[tuple[int, int], float] = {}
    for idx, pos in enumerate(route):
        if pos not in visit_time:
            visit_time[pos] = idx / n_steps

    # 渲染 53×7 真实提交格子
    cell_els = []
    for c, week in enumerate(weeks):
        for r, day in enumerate(week["contributionDays"]):
            if r >= 7:
                continue
            lvl = day["contributionLevel"]
            fill = t["levels"].get(lvl, t["levels"]["NONE"])
            x = ox + c * step
            y = oy + r * step
            if lvl != "NONE" and (c, r) in visit_time:
                vt = visit_time[(c, r)]
                t1 = max(0.001, vt - 0.005)
                t2 = min(0.96, vt + 0.006)
                t3 = min(0.992, t2 + 0.22)
                t4 = min(0.999, t3 + 0.06)
                empty = t["levels"]["NONE"]
                cell_els.append(
                    f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3.2" fill="{fill}" stroke="{t["cell_stroke"]}" stroke-width="0.6">'
                    f'<animate attributeName="fill" dur="{dur:.1f}s" repeatCount="indefinite" '
                    f'values="{fill};{fill};{empty};{empty};{fill};{fill}" '
                    f'keyTimes="0;{t1:.4f};{t2:.4f};{t3:.4f};{t4:.4f};1"/>'
                    f"</rect>"
                )
            else:
                cell_els.append(
                    f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3.2" fill="{fill}" stroke="{t["cell_stroke"]}" stroke-width="0.6"/>'
                )

    # 构造 8 节发光像素蛇（使用 SMIL x/y values，兼容 GitHub img 渲染）
    snake_colors = t["snake"]
    snake_els = []
    # 从尾巴画到蛇头，让蛇头永远在最上层
    for seg in range(len(snake_colors) - 1, -1, -1):
        pad = 0 if seg == 0 else (1 if seg < 4 else (2 if seg < 6 else 3))
        sz = cell - pad * 2
        xs = []
        ys = []
        for i in range(n_steps + 1):
            cx, cy = route[(i - seg) % n_steps]
            xs.append(str(ox + cx * step + pad))
            ys.append(str(oy + cy * step + pad))
        x_vals = ";".join(xs)
        y_vals = ";".join(ys)
        op = 1.0 if seg == 0 else max(0.45, 0.96 - seg * 0.07)
        rx = 4 if seg == 0 else 3.2
        snake_els.append(
            f'<rect width="{sz}" height="{sz}" rx="{rx}" fill="{snake_colors[seg]}" opacity="{op:.2f}">'
            f'<animate attributeName="x" values="{x_vals}" dur="{dur:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{y_vals}" dur="{dur:.1f}s" repeatCount="indefinite"/>'
            f"</rect>"
        )

    # 蛇头小眼睛（2 颗像素点跟着第 0 节走）
    ex1 = ";".join(str(ox + route[i % n_steps][0] * step + 4) for i in range(n_steps + 1))
    ex2 = ";".join(str(ox + route[i % n_steps][0] * step + 9) for i in range(n_steps + 1))
    ey = ";".join(str(oy + route[i % n_steps][1] * step + 5) for i in range(n_steps + 1))
    snake_els.append(
        f'<rect width="2.4" height="2.4" rx="1" fill="{t["eye"]}">'
        f'<animate attributeName="x" values="{ex1}" dur="{dur:.1f}s" repeatCount="indefinite"/>'
        f'<animate attributeName="y" values="{ey}" dur="{dur:.1f}s" repeatCount="indefinite"/>'
        f"</rect>"
    )
    snake_els.append(
        f'<rect width="2.4" height="2.4" rx="1" fill="{t["eye"]}">'
        f'<animate attributeName="x" values="{ex2}" dur="{dur:.1f}s" repeatCount="indefinite"/>'
        f'<animate attributeName="y" values="{ey}" dur="{dur:.1f}s" repeatCount="indefinite"/>'
        f"</rect>"
    )

    # 图例
    legend_keys = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
    legend_svg = "".join(
        f'<rect x="{1072 + i * 16}" y="13" width="11" height="11" rx="2.4" fill="{t["levels"][k]}" stroke="{t["cell_stroke"]}" stroke-width="0.6"/>'
        for i, k in enumerate(legend_keys)
    )

    cells_str = "\n    ".join(cell_els)
    snake_str = "\n    ".join(snake_els)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="202" viewBox="0 0 1200 202" fill="none" role="img" aria-label="提交热力图与自动巡航贪吃蛇">
  <defs>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
    </style>
  </defs>

  <rect x="1" y="1" width="1198" height="200" rx="15" fill="{t['panel']}" stroke="{t['border']}" stroke-width="1.2"/>
  <path d="M 1 16 Q 1 1 16 1 L 1184 1 Q 1199 1 1199 16 L 1199 36 L 1 36 Z" fill="{t['bar']}"/>
  <line x1="1" y1="36" x2="1199" y2="36" stroke="{t['border_sub']}" stroke-width="1"/>

  <circle cx="20" cy="18.5" r="3.6" fill="{t['green']}"/>
  <text x="32" y="22.5" class="sans" font-size="12" font-weight="600" fill="{t['text']}">[小组件] 近一年提交热力图 · 自动巡航贪吃蛇<tspan font-size="11.5" font-weight="400" fill="{t['dim']}">   共 {s['total']} 次提交 · 活跃 {s['active_days']} 天（主页可手动玩）</tspan></text>

  <text x="1064" y="22.5" text-anchor="end" class="sans" font-size="10.5" fill="{t['dim']}">少</text>
  {legend_svg}
  <text x="1158" y="22.5" class="sans" font-size="10.5" fill="{t['dim']}">多</text>

  <!-- 星期标签 -->
  <text x="{ox - 12}" y="{oy + 1 * step + 11}" text-anchor="end" class="sans" font-size="10.5" fill="{t['dim']}">一</text>
  <text x="{ox - 12}" y="{oy + 3 * step + 11}" text-anchor="end" class="sans" font-size="10.5" fill="{t['dim']}">三</text>
  <text x="{ox - 12}" y="{oy + 5 * step + 11}" text-anchor="end" class="sans" font-size="10.5" fill="{t['dim']}">五</text>

  <g>
    {cells_str}
  </g>
  <g>
    {snake_str}
  </g>
</svg>
'''


def render_widgets(theme: str, s: dict) -> str:
    t = THEMES[theme]
    # 卡片 1：近 26 周真实提交折线图
    wt = s["weekly_totals"] or [0] * 26
    max_w = max(wt) if max(wt) > 0 else 1
    gx, gy, gw, gh = 22, 126, 344, 48
    pts = []
    for i, val in enumerate(wt):
        px = gx + (i / max(1, len(wt) - 1)) * gw
        py = gy + gh - (val / max_w) * (gh - 8) - 2
        pts.append(f"{px:.1f},{py:.1f}")
    poly_pts = " ".join(pts)
    area_pts = f"{gx},{gy + gh} {poly_pts} {gx + gw},{gy + gh}"

    # 卡片 2：常用语言终端进度条
    langs = [
        ("TypeScript / Vue", 14, t["accent"], "主力"),
        ("Go", 13, t["green"], "主力"),
        ("Python", 10, t["amber"], "常用"),
        ("Rust / Tauri", 8, t["accent2"], "桌面"),
        ("C# / Java", 7, t["purple"], "客户端"),
    ]
    lang_rows = []
    for i, (name, filled, color, tag) in enumerate(langs):
        y = 70 + i * 24
        blocks = []
        for b in range(16):
            bx = 556 + b * 11
            bfill = color if b < filled else t["border_sub"]
            bop = "0.92" if b < filled else "0.55"
            blocks.append(f'<rect x="{bx}" y="{y - 9}" width="8" height="10" rx="1.8" fill="{bfill}" opacity="{bop}"/>')
        lang_rows.append(
            f'<text x="426" y="{y}" class="mono" font-size="11.5" fill="{t["text_sub"]}">{name}</text>'
            + "".join(blocks)
            + f'<text x="774" y="{y}" text-anchor="end" class="sans" font-size="11" fill="{t["dim"]}">{tag}</text>'
        )
    langs_svg = "\n  ".join(lang_rows)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="196" viewBox="0 0 1200 196" fill="none" role="img" aria-label="极客小组件仪表盘">
  <defs>
    <linearGradient id="areaGrad" x1="0" y1="126" x2="0" y2="176" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['green']}" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="{t['green']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="glint" x1="0" y1="0" x2="70" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="barClip"><rect x="556" y="56" width="176" height="122"/></clipPath>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
      @keyframes eyeBlink {{
        0%, 92%, 100% {{ transform: scaleY(1); }}
        96% {{ transform: scaleY(0.12); }}
      }}
      @keyframes pawL {{ 0%, 100% {{ transform: translateY(0); }} 50% {{ transform: translateY(-3px); }} }}
      @keyframes pawR {{ 0%, 100% {{ transform: translateY(-3px); }} 50% {{ transform: translateY(0); }} }}
      @keyframes floatUp {{
        0% {{ transform: translateY(8px); opacity: 0; }}
        30% {{ opacity: 0.9; }}
        100% {{ transform: translateY(-20px); opacity: 0; }}
      }}
      @keyframes glintMove {{ 0% {{ transform: translateX(-80px); }} 100% {{ transform: translateX(220px); }} }}
      .eyes {{ transform-origin: 896px 104px; animation: eyeBlink 4s infinite; }}
      .pawl {{ animation: pawL 0.42s steps(2) infinite; }}
      .pawr {{ animation: pawR 0.42s steps(2) infinite; }}
      .f1 {{ animation: floatUp 2.6s ease-out infinite; }}
      .f2 {{ animation: floatUp 2.6s ease-out 0.9s infinite; }}
      .f3 {{ animation: floatUp 2.6s ease-out 1.8s infinite; }}
      .glint-bar {{ animation: glintMove 4.2s ease-in-out infinite; }}
      @media (prefers-reduced-motion: reduce) {{
        .eyes, .pawl, .pawr, .f1, .f2, .f3, .glint-bar {{ animation: none; }}
      }}
    </style>
  </defs>

  <!-- 卡片 1：活跃统计 + 近 26 周真实提交曲线 -->
  <rect x="1" y="1" width="388" height="194" rx="14" fill="{t['panel']}" stroke="{t['border']}" stroke-width="1.2"/>
  <path d="M 1 15 Q 1 1 15 1 L 375 1 Q 389 1 389 15 L 389 35 L 1 35 Z" fill="{t['bar']}"/>
  <line x1="1" y1="35" x2="389" y2="35" stroke="{t['border_sub']}" stroke-width="1"/>
  <text x="20" y="22" class="mono" font-size="11" font-weight="600" fill="{t['green']}">[01]</text>
  <text x="50" y="22" class="sans" font-size="12" font-weight="600" fill="{t['text']}">活跃数据 · 近 26 周趋势</text>

  <text x="24" y="68" class="mono" font-size="22" font-weight="700" fill="{t['text']}">{s['total']}</text>
  <text x="24" y="85" class="sans" font-size="11" fill="{t['dim']}">近一年提交</text>

  <text x="116" y="68" class="mono" font-size="22" font-weight="700" fill="{t['accent']}">{s['releases']}</text>
  <text x="116" y="85" class="sans" font-size="11" fill="{t['dim']}">公开版本</text>

  <text x="206" y="68" class="mono" font-size="22" font-weight="700" fill="{t['green']}">{s['longest_streak']}天</text>
  <text x="206" y="85" class="sans" font-size="11" fill="{t['dim']}">最长连击</text>

  <text x="296" y="68" class="mono" font-size="22" font-weight="700" fill="{t['purple']}">{s['max_day']}次</text>
  <text x="296" y="85" class="sans" font-size="11" fill="{t['dim']}">单日最高</text>

  <rect x="20" y="106" width="348" height="72" rx="8" fill="{t['bg']}" stroke="{t['border_sub']}" stroke-width="1"/>
  <text x="30" y="121" class="sans" font-size="10" fill="{t['dim']}">每周提交曲线（真实数据自动生成）</text>
  <polygon points="{area_pts}" fill="url(#areaGrad)"/>
  <polyline points="{poly_pts}" fill="none" stroke="{t['green']}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>

  <!-- 卡片 2：常用语言终端进度条 -->
  <rect x="406" y="1" width="388" height="194" rx="14" fill="{t['panel']}" stroke="{t['border']}" stroke-width="1.2"/>
  <path d="M 406 15 Q 406 1 420 1 L 780 1 Q 794 1 794 15 L 794 35 L 406 35 Z" fill="{t['bar']}"/>
  <line x1="406" y1="35" x2="794" y2="35" stroke="{t['border_sub']}" stroke-width="1"/>
  <text x="425" y="22" class="mono" font-size="11" font-weight="600" fill="{t['accent']}">[02]</text>
  <text x="455" y="22" class="sans" font-size="12" font-weight="600" fill="{t['text']}">常用语言 · 顺手度</text>
  <text x="774" y="22" text-anchor="end" class="mono" font-size="10.5" fill="{t['dim']}">top --lang</text>

  {langs_svg}
  <g clip-path="url(#barClip)">
    <rect x="556" y="56" width="60" height="122" fill="url(#glint)" class="glint-bar"/>
  </g>

  <!-- 卡片 3：像素敲代码小猫桌宠 -->
  <rect x="811" y="1" width="388" height="194" rx="14" fill="{t['panel']}" stroke="{t['border']}" stroke-width="1.2"/>
  <path d="M 811 15 Q 811 1 825 1 L 1185 1 Q 1199 1 1199 15 L 1199 35 L 811 35 Z" fill="{t['bar']}"/>
  <line x1="811" y1="35" x2="1199" y2="35" stroke="{t['border_sub']}" stroke-width="1"/>
  <text x="830" y="22" class="mono" font-size="11" font-weight="600" fill="{t['purple']}">[03]</text>
  <text x="860" y="22" class="sans" font-size="12" font-weight="600" fill="{t['text']}">像素桌宠 · 摸鱼监视器</text>

  <!-- 小舞台 -->
  <rect x="830" y="52" width="142" height="126" rx="10" fill="{t['bg']}" stroke="{t['border_sub']}" stroke-width="1"/>
  <!-- 漂浮代码字符 -->
  <text x="854" y="84" class="mono f1" font-size="11" fill="{t['accent']}">01</text>
  <text x="928" y="80" class="mono f2" font-size="11" fill="{t['green']}">{{}}</text>
  <text x="892" y="72" class="mono f3" font-size="10" fill="{t['purple']}">&lt;/&gt;</text>

  <!-- 像素小猫 -->
  <!-- 耳朵 -->
  <rect x="870" y="78" width="12" height="12" rx="2" fill="{t['cat_body']}"/>
  <rect x="873" y="82" width="6" height="6" rx="1" fill="{t['cat_ear']}"/>
  <rect x="910" y="78" width="12" height="12" rx="2" fill="{t['cat_body']}"/>
  <rect x="913" y="82" width="6" height="6" rx="1" fill="{t['cat_ear']}"/>
  <!-- 头与身体 -->
  <rect x="868" y="88" width="56" height="42" rx="10" fill="{t['cat_body']}"/>
  <rect x="864" y="122" width="64" height="24" rx="8" fill="{t['cat_body']}"/>
  <!-- 眼睛（会眨） -->
  <g class="eyes">
    <rect x="881" y="102" width="7" height="7" rx="2" fill="{t['eye']}"/>
    <rect x="904" y="102" width="7" height="7" rx="2" fill="{t['eye']}"/>
  </g>
  <!-- 鼻子与腮红 -->
  <rect x="893" y="111" width="6" height="4" rx="1.5" fill="{t['cat_ear']}"/>
  <rect x="874" y="112" width="6" height="3" rx="1.5" fill="{t['cat_ear']}" opacity="0.5"/>
  <rect x="912" y="112" width="6" height="3" rx="1.5" fill="{t['cat_ear']}" opacity="0.5"/>
  <!-- 交替敲键盘的小爪子 -->
  <rect x="875" y="135" width="12" height="9" rx="4" fill="{t['cat_shade']}" class="pawl"/>
  <rect x="905" y="135" width="12" height="9" rx="4" fill="{t['cat_shade']}" class="pawr"/>
  <!-- 笔记本电脑 -->
  <rect x="858" y="143" width="76" height="10" rx="3" fill="{t['laptop']}"/>
  <rect x="866" y="153" width="60" height="5" rx="2" fill="{t['border']}"/>
  <rect x="886" y="146" width="20" height="3" rx="1.5" fill="{t['accent']}" opacity="0.85"/>
  <!-- 桌面线 -->
  <line x1="842" y1="160" x2="960" y2="160" stroke="{t['border']}" stroke-width="1.5"/>

  <!-- 右侧状态文字 -->
  <text x="990" y="76" class="sans" font-size="12" fill="{t['dim']}">当前状态</text>
  <text x="990" y="96" class="sans" font-size="13.5" font-weight="650" fill="{t['green']}">● 认真敲代码中...</text>

  <text x="990" y="124" class="sans" font-size="12" fill="{t['dim']}">今日燃料</text>
  <text x="990" y="144" class="sans" font-size="13" fill="{t['text_sub']}">冰美式 / 可乐续航中</text>

  <rect x="990" y="156" width="186" height="22" rx="6" fill="{t['chip']}" stroke="{t['border']}" stroke-width="0.9"/>
  <text x="1083" y="171" text-anchor="middle" class="sans" font-size="11" fill="{t['accent']}">去主页可给它投喂咖啡 →</text>
</svg>
'''


def render_stack(theme: str) -> str:
    t = THEMES[theme]
    cols = [
        ("后端与数据/", "drwxr-xr-x", t["accent"], "d1", [
            [("Go", 46), ("Python", 70), ("Rust", 58)],
            [("MySQL", 66), ("Redis", 62), ("Kafka", 62)],
            [("REST API", 84), ("权限 / 2FA", 84)],
        ]),
        ("前端页面/", "drwxr-xr-x", t["accent2"], "d2", [
            [("TypeScript", 96), ("Vue 3", 64), ("Nuxt", 58)],
            [("Vite", 54), ("Ant Design Vue", 124)],
            [("HTML / CSS", 96), ("响应式布局", 84)],
        ]),
        ("桌面与客户端/", "drwxr-xr-x", t["green"], "d3", [
            [("Tauri", 64), ("C#", 46), ("VB.NET", 72)],
            [(".NET / WPF", 92), ("Java / Fabric", 110)],
            [("OTA 更新", 90), ("Win / macOS", 92)],
        ]),
        ("部署与工具/", "drwxr-xr-x", t["purple"], "d4", [
            [("Docker", 72), ("Nginx", 66), ("Linux", 66)],
            [("GitHub Actions", 120), ("1Panel", 68)],
            [("AI 编程", 84), ("自动化脚本", 88)],
        ]),
    ]
    cards = []
    for i, (title, perm, col, cls, rows) in enumerate(cols):
        x = 1 + i * 304
        chips = []
        for r, row in enumerate(rows):
            cx = x + 19
            cy = 84 + r * 33
            for label, w in row:
                chips.append(
                    f'<rect x="{cx}" y="{cy}" width="{w}" height="25" rx="6" fill="{t["chip"]}" stroke="{t["border"]}" stroke-width="1"/>'
                    f'<text x="{cx + w / 2:.1f}" y="{cy + 16.5}" text-anchor="middle" class="chip-t">{label}</text>'
                )
                cx += w + 8
        cards.append(f'''  <rect x="{x}" y="1" width="286" height="192" rx="14" fill="{t['panel']}" stroke="{t['border']}" stroke-width="1.2"/>
  <text x="{x + 19}" y="25" class="mono" font-size="10.5" fill="{t['dim']}">{perm}</text>
  <circle cx="{x + 264}" cy="21" r="3.6" fill="{col}" class="{cls}"/>
  <text x="{x + 19}" y="52" class="sans" font-size="16" font-weight="650" fill="{t['text']}">{title}</text>
  <line x1="{x + 19}" y1="68" x2="{x + 267}" y2="68" stroke="{t['border_sub']}" stroke-width="1" stroke-dasharray="3 3"/>
  ''' + "\n  ".join(chips))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="194" viewBox="0 0 1200 194" fill="none" role="img" aria-label="常用技术栈">
  <defs>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
      .chip-t {{ font-family: {FONT_MONO}, {FONT_SANS}; font-size: 11px; fill: {t['text_sub']}; font-weight: 500; }}
      @keyframes led {{ 0%, 100% {{ opacity: 0.35; }} 50% {{ opacity: 1; }} }}
      .d1 {{ animation: led 2.8s ease-in-out infinite; }}
      .d2 {{ animation: led 2.8s ease-in-out 0.7s infinite; }}
      .d3 {{ animation: led 2.8s ease-in-out 1.4s infinite; }}
      .d4 {{ animation: led 2.8s ease-in-out 2.1s infinite; }}
      @media (prefers-reduced-motion: reduce) {{ .d1, .d2, .d3, .d4 {{ animation: none; opacity: 1; }} }}
    </style>
  </defs>
{chr(10).join(cards)}
</svg>
'''


def render_footer(theme: str) -> str:
    t = THEMES[theme]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="42" viewBox="0 0 1200 42" fill="none" role="img" aria-label="状态底栏">
  <defs>
    <clipPath id="stClip"><rect x="1" y="5" width="1198" height="32" rx="9"/></clipPath>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
      @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0.25; }} }}
      .dot {{ animation: blink 1.8s ease-in-out infinite; }}
      @media (prefers-reduced-motion: reduce) {{ .dot {{ animation: none; }} }}
    </style>
  </defs>
  <g clip-path="url(#stClip)">
    <rect x="1" y="5" width="1198" height="32" fill="{t['bar']}"/>
    <!-- 左侧 NORMAL 块（Vim/Tmux 风格） -->
    <polygon points="1,5 94,5 106,21 94,37 1,37" fill="{t['accent']}"/>
    <text x="48" y="25" text-anchor="middle" class="mono" font-size="11" font-weight="700" fill="{t['status_fg']}">NORMAL</text>

    <polygon points="94,5 206,5 218,21 206,37 94,37 106,21" fill="{t['chip']}"/>
    <text x="155" y="25" text-anchor="middle" class="sans" font-size="11.5" fill="{t['text_sub']}">广东 · 深圳</text>

    <text x="600" y="25" text-anchor="middle" class="sans" font-size="11.5" fill="{t['muted']}">谢谢路过 · 有事欢迎发邮件 johnson@eoait.com</text>

    <!-- 右侧块 -->
    <polygon points="996,5 1112,5 1100,21 1112,37 996,37 984,21" fill="{t['chip']}"/>
    <text x="1048" y="25" text-anchor="middle" class="mono" font-size="11" fill="{t['text_sub']}">@johnson-0908</text>

    <polygon points="1112,5 1199,5 1199,37 1112,37 1100,21" fill="{t['green']}"/>
    <circle cx="1126" cy="21" r="3" fill="{t['status_fg']}" class="dot"/>
    <text x="1161" y="25" text-anchor="middle" class="mono" font-size="11" font-weight="700" fill="{t['status_fg']}">UTF-8</text>
  </g>
  <rect x="1" y="5" width="1198" height="32" rx="9" stroke="{t['border']}" stroke-width="1"/>
</svg>
'''


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", help="可选：使用本地 GraphQL JSON 文件生成 SVG")
    args = parser.parse_args()

    if args.input:
        raw = json.loads(Path(args.input).read_text(encoding="utf-8"))
        user = raw["data"].get("viewer") or raw["data"]["user"]
    else:
        if not TOKEN:
            print("跳过更新：未设置 GITHUB_TOKEN 或 PROFILE_TOKEN。", file=sys.stderr)
            return 1
        fetched = fetch_graphql(USERNAME, TOKEN)
        has_pat = bool(os.environ.get("PROFILE_TOKEN"))
        if not has_pat and CACHE_JSON.exists():
            prev = json.loads(CACHE_JSON.read_text(encoding="utf-8"))
            prev_total = prev["contributionsCollection"]["contributionCalendar"]["totalContributions"]
            new_total = fetched["contributionsCollection"]["contributionCalendar"]["totalContributions"]
            if new_total < prev_total:
                # 默认 GITHUB_TOKEN 看不到私有提交，保留快照热力图仅更新公开仓库与 Release 数
                fetched["contributionsCollection"] = prev["contributionsCollection"]
        user = fetched

    CACHE_JSON.write_text(json.dumps(user, ensure_ascii=False), encoding="utf-8")
    stats = compute_stats(user)

    ASSETS.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        (ASSETS / f"terminal-geek-{theme}.svg").write_text(render_terminal(theme, stats), encoding="utf-8")
        (ASSETS / f"snake-geek-{theme}.svg").write_text(render_snake(theme, stats), encoding="utf-8")
        (ASSETS / f"widgets-geek-{theme}.svg").write_text(render_widgets(theme, stats), encoding="utf-8")
        (ASSETS / f"stack-geek-{theme}.svg").write_text(render_stack(theme), encoding="utf-8")
        (ASSETS / f"footer-geek-{theme}.svg").write_text(render_footer(theme), encoding="utf-8")

    print(
        f"生成成功: total={stats['total']} active={stats['active_days']} "
        f"max={stats['max_day']} streak={stats['longest_streak']} "
        f"pub_repos={stats['pub_repos']} releases={stats['releases']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
