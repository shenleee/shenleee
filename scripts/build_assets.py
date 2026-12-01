#!/usr/bin/env python3
"""Generate the light/dark SVGs used by README.md.

Run from the repo root:  python3 scripts/build_assets.py
Edit the CONTENT section, re-run, commit the assets/ folder.

Layout: a 6-column grid on a 900px canvas (column 135px, gutter 18px).
Backgrounds are transparent so the page sits directly on GitHub's own background.
"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

SANS = ("-apple-system, BlinkMacSystemFont, 'Helvetica Neue', 'Segoe UI', "
        "'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', Roboto, Arial, sans-serif")
SERIF = "ui-serif, 'New York', 'Iowan Old Style', Georgia, 'Songti SC', serif"
MONO = "ui-monospace, 'SF Mono', Menlo, Consolas, monospace"

W = 900
COL, GUT = 135, 18
def col(n):  # x of column n (1-based)
    return (n - 1) * (COL + GUT)

THEMES = {
    # ink / secondary ink / label ink / hairline / accent (links only)
    "light": dict(ink="#111111", ink2="#4B5159", ink3="#6E7681", rule="#D8DEE4", accent="#C2410C"),
    "dark":  dict(ink="#F0F3F6", ink2="#B1B8C0", ink3="#8B949E", rule="#30363D", accent="#FF8A5C"),
}

# ---------------------------------------------------------------- CONTENT
NAME = "Li Shen"
FACTS = [("Based in", "Singapore"), ("Works in", "Gaming industry")]
MOTTO_LABEL = "Principle"
MOTTO = ["“If it saves me 10 seconds every day,", "it’s worth building.”"]

SECTION = "Selected work"

PROJECTS = [
    dict(slug="dourate", kind="Chrome extension", title="DouRate",
         desc=["Douban and IMDb ratings on every Netflix,", "Prime Video and Disney+ title."],
         zh="在流媒体卡片上直接看豆瓣与 IMDb 评分。",
         facts=[("Platforms", "Netflix, Prime Video, Disney+")],
         link="Install ↗"),
    dict(slug="reelscore", kind="Chrome extension", title="ReelScore",
         desc=["IMDb scores on every Netflix, Prime Video", "and Disney+ title, looked up on your device."],
         zh="在 Netflix、Prime Video、Disney+ 上显示 IMDb 评分。",
         facts=[("Platforms", "Netflix, Prime Video, Disney+")],
         link="Install ↗"),
    dict(slug="mimi-math", kind="Android app", title="mimi-math", title_zh="咪咪数学宝",
         desc=["The 90s kids’ math-learning gadget, rebuilt", "as an offline Android app."],
         zh="模拟 90 年代儿童数学学习机：报题、口算、九九乘法口诀。",
         facts=[("Requires", "Android 5.0+")],
         link="Download ↗"),
]
# -------------------------------------------------------------------------


def svg(h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" '
            f'role="img" aria-label="{escape(title)}"><title>{escape(title)}</title>{body}</svg>\n')


def text(x, y, s, size, fill, weight=400, family=SANS, tracking=0.0, anchor="start", style=""):
    ls = f' letter-spacing="{tracking}em"' if tracking else ""
    st = f' font-style="{style}"' if style else ""
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{ls}{st}>{escape(s)}</text>')


def label(x, y, s, t, anchor="start"):
    """Small all-caps label, letter-spaced (+10%)."""
    return text(x, y, s.upper(), 13, t["ink3"], 600, tracking=0.1, anchor=anchor)


def rule(y, t, weight=1, color=None):
    return f'<rect x="0" y="{y}" width="{W}" height="{weight}" fill="{color or t["rule"]}"/>'


def est_width(s, size):
    return sum(size if ord(ch) > 0x2E80 else size * 0.56 for ch in s)


def header(t):
    """Quiet masthead: name, one line of facts, the motto — no rules, no display type."""
    h = 156
    b = text(0, 44, NAME, 34, t["ink"], 600, tracking=-0.02)
    b += text(0, 82, "  \u00b7  ".join(v for _, v in FACTS), 18, t["ink2"], 400)
    b += text(0, 128, " ".join(MOTTO), 18, t["ink3"], 400, family=SERIF, style="italic")
    alt = f'{NAME}. ' + ". ".join(f"{k} {v}" for k, v in FACTS) + ". " + " ".join(MOTTO)
    return svg(h, b, alt)


def section(t):
    h = 80
    b = label(col(1), 60, SECTION, t)
    return svg(h, b, SECTION)


def project(i, p, t, last=False):
    h = 330
    b = rule(0, t)
    b += label(W, 46, p["kind"], t, anchor="end")
    x = col(2)
    b += text(x, 106, p["title"], 48, t["ink"], 700, tracking=-0.035)
    if p.get("title_zh"):
        b += text(x + est_width(p["title"], 48) * 0.93 + 14, 106, p["title_zh"], 26, t["ink3"], 500)
    b += text(x, 152, p["desc"][0], 24, t["ink2"], 400, tracking=-0.012)
    b += text(x, 184, p["desc"][1], 24, t["ink2"], 400, tracking=-0.012)
    b += text(x, 220, p["zh"], 17, t["ink3"], 400)
    # facts on the grid: cols 2-3, col 4, cols 5-6
    for (k, v), cx in zip(p["facts"], (col(2), col(4), col(5))):
        b += label(cx, 270, k, t)
        b += text(cx, 298, v, 17, t["ink"], 500)
    b += text(col(1), 298, p["link"], 17, t["accent"], 600)
    if last:
        b += rule(h - 1, t)
    alt = (f'{p["title"]} ({p["kind"]}): {" ".join(p["desc"])} {p["zh"]} '
           + ". ".join(f"{k}: {v}" for k, v in p["facts"]) + f'. {p["link"].rstrip(" ↗")}.')
    return svg(h, b, alt)


for old in OUT.glob("*.svg"):
    old.unlink()
for name, t in THEMES.items():
    (OUT / f"header-{name}.svg").write_text(header(t), encoding="utf-8")
    (OUT / f"section-work-{name}.svg").write_text(section(t), encoding="utf-8")
    for i, p in enumerate(PROJECTS, 1):
        (OUT / f"work-{p['slug']}-{name}.svg").write_text(
            project(i, p, t, last=(i == len(PROJECTS))), encoding="utf-8")
print("wrote", len(list(OUT.glob("*.svg"))), "SVGs")
