#!/usr/bin/env python3
"""Generate dark_mode.svg and light_mode.svg for 0G-Bhqc's GitHub profile README.

Builds a Science-Symbol Optical-Illusion portrait from assets/avatar.png (Math,
Physics, Chemistry, and Biology glyphs) beside a sine-wave-indented Neofetch panel.
Queries live public GitHub stats when GITHUB_TOKEN or unauthenticated API is available.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import math
import os
import urllib.request
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
AVATAR_PATH = ROOT / "assets" / "avatar.png"
USERNAME = "0G-Bhqc"

COLS = 44
ROWS = 22

DENSE_GLYPHS = "∑∫∂∇λψΦΔθπΩ∞≈≡⊗⊕αβγμρτωσ∮∬∏√∈∀∃⊂∩∪⊥∥∠"
MID_GLYPHS = "fxdyt±×÷≠≤≥→←↔=+-·:;'^°"
LIGHT_GLYPHS = "·.,:;'"

MICRO_FORMULAS = [
    "iℏ∂ψ=Ĥψ",
    "ΔG=ΔH-TΔS",
    "eⁱπ+1=0",
    "∇·E=ρ/ε₀",
    "∇²Φ=4πGρ",
    "PV=nRT",
    "ATP→ADP",
    "∑π(a|s)",
    "σ(Wx+b)",
    "L=𝔼[log]",
    "H₂O⇌H⁺",
    "pKa=-lgK",
    "F=−∇U(r)",
    "∫p(x)dx",
    "α→β→γ",
    "dS≥δQ/T",
]

THEMES = {
    "dark": {
        "bg": "#0d1117",
        "border": "#30363d",
        "fg": "#e6edf3",
        "muted": "#8b949e",
        "accent": "#58a6ff",
        "accent2": "#7ee787",
        "warn": "#d29922",
        "dot": "#30363d",
        "curve": "#30363d",
        "curve_hi": "#484f58",
        "art_bright": "#7d8590",
        "art_accent": "#8b949e",
        "art_mid": "#484f58",
        "art_dim": "#21262d",
        "swatches": ["#ff7b72", "#ffa657", "#d29922", "#7ee787", "#58a6ff", "#bc8cff", "#39d353", "#e6edf3"],
        "invert": False,
    },
    "light": {
        "bg": "#ffffff",
        "border": "#d0d7de",
        "fg": "#1f2328",
        "muted": "#656d76",
        "accent": "#0969da",
        "accent2": "#1a7f37",
        "warn": "#9a6700",
        "dot": "#d0d7de",
        "curve": "#d0d7de",
        "curve_hi": "#afb8c1",
        "art_bright": "#0a3069",
        "art_accent": "#0969da",
        "art_mid": "#57606a",
        "art_dim": "#afb8c1",
        "swatches": ["#cf222e", "#bc4c00", "#9a6700", "#1a7f37", "#0969da", "#8250df", "#1b7c83", "#24292f"],
        "invert": True,
    },
}


def gh_get(url: str) -> dict | None:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "0G-Bhqc-profile-card"}
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None


def _repo_short_name(item: dict) -> str:
    repo_url = item.get("repository_url", "")
    return repo_url.rsplit("/", 1)[-1] if repo_url else "repo"


def _format_repo_counts(items: list[dict], max_len: int = 34) -> str:
    counts: dict[str, int] = {}
    for item in items:
        name = _repo_short_name(item)
        counts[name] = counts.get(name, 0) + 1
    ordered = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0].lower()))
    parts: list[str] = []
    for name, cnt in ordered:
        token = f"{name} ×{cnt}" if cnt > 1 else name
        candidate = ", ".join(parts + [token])
        if len(candidate) <= max_len:
            parts.append(token)
        else:
            if parts:
                parts.append("...")
            break
    return ", ".join(parts)


def fetch_stats() -> dict:
    today = dt.date.today()
    created = dt.date(2025, 8, 18)
    public_repos = 29
    merged_upstream = 7
    merged_detail = "lmms-eval ×5, 3Dmol.js, molstar"
    open_upstream = 17
    open_detail = "16 review, 1 draft · 13 repos"

    user = gh_get(f"https://api.github.com/users/{USERNAME}")
    if user:
        public_repos = int(user.get("public_repos", public_repos))
        if user.get("created_at"):
            created = dt.date.fromisoformat(user["created_at"][:10])

    merged = gh_get(
        f"https://api.github.com/search/issues?q=author:{USERNAME}+type:pr+is:merged+-user:{USERNAME}&per_page=100"
    )
    if merged and "items" in merged:
        items = merged["items"]
        merged_upstream = len(items)
        if items:
            merged_detail = _format_repo_counts(items)

    opened = gh_get(
        f"https://api.github.com/search/issues?q=author:{USERNAME}+type:pr+is:open+-user:{USERNAME}&per_page=100"
    )
    if opened and "items" in opened:
        items = opened["items"]
        open_upstream = len(items)
        open_draft = sum(1 for it in items if it.get("draft"))
        open_ready = open_upstream - open_draft
        open_repos = len({_repo_short_name(it) for it in items})
        if open_draft:
            open_detail = f"{open_ready} review, {open_draft} draft · {open_repos} repos"
        else:
            open_detail = f"{open_ready} review · {open_repos} repos"

    days = max(0, (today - created).days)
    years, rem = divmod(days, 365)
    months, rem_days = divmod(rem, 30)
    return {
        "uptime": f"{years}y {months}m {rem_days}d",
        "created": created.isoformat(),
        "today": today.isoformat(),
        "public_repos": public_repos,
        "merged_upstream": merged_upstream,
        "merged_detail": merged_detail,
        "open_upstream": open_upstream,
        "open_detail": open_detail,
    }


def build_symbol_grid(path: Path) -> list[list[tuple[str, float]]]:
    img = Image.open(path).convert("L")
    img = img.filter(ImageFilter.GaussianBlur(radius=11))
    img = ImageEnhance.Contrast(img).enhance(2.1)
    img = img.resize((COLS, ROWS), Image.Resampling.LANCZOS)
    px = img.load()

    canvas: list[list[str]] = []
    for y in range(ROWS):
        row_chars: list[str] = []
        formula = MICRO_FORMULAS[y % len(MICRO_FORMULAS)]
        offset = (y * 13) % (COLS - len(formula))
        stream_pos = y * 17
        for x in range(COLS):
            if offset <= x < offset + len(formula):
                row_chars.append(formula[x - offset])
            else:
                row_chars.append(DENSE_GLYPHS[(stream_pos + x) % len(DENSE_GLYPHS)])
        canvas.append(row_chars)

    return [[(canvas[y][x], px[x, y] / 255.0) for x in range(COLS)] for y in range(ROWS)]


def render_portrait_svg(grid: list[list[tuple[str, float]]], t: dict, art_x: float, art_y0: float, art_lh: float) -> str:
    out: list[str] = []
    invert = t["invert"]
    for y, row in enumerate(grid):
        yy = art_y0 + y * art_lh
        tspans: list[str] = []
        for x, (ch, raw_v) in enumerate(row):
            if invert:
                if raw_v < 0.34:
                    color, weight, glyph = t["art_bright"], "700", ch
                elif raw_v < 0.56:
                    color, weight, glyph = t["art_accent"], "600", ch
                elif raw_v < 0.78:
                    color, weight, glyph = t["art_dim"], "400", MID_GLYPHS[(y * 11 + x * 3) % len(MID_GLYPHS)]
                else:
                    color, weight, glyph = t["art_dim"], "400", ("·" if (x + y) % 2 == 0 else " ")
            else:
                if raw_v > 0.74:
                    color = t["art_accent"] if (x + y) % 5 == 0 else t["art_bright"]
                    weight, glyph = "600", ch
                elif raw_v > 0.52:
                    color, weight, glyph = t["art_mid"], "400", ch
                elif raw_v > 0.30:
                    color, weight, glyph = t["art_dim"], "400", LIGHT_GLYPHS[(x * 7 + y * 3) % len(LIGHT_GLYPHS)]
                else:
                    color, weight, glyph = t["art_dim"], "400", " "
            tspans.append(f'<tspan fill="{color}" font-weight="{weight}">{html.escape(glyph)}</tspan>')
        out.append(
            f'<text x="{art_x}" y="{yy:.1f}" font-size="11.4" textLength="316" lengthAdjust="spacingAndGlyphs" xml:space="preserve">{"".join(tspans)}</text>'
        )
    return "".join(out)


def wave_offset(y_norm: float) -> float:
    return 14.0 + 13.0 * math.sin(y_norm * math.pi * 1.85 - 0.55)


def build_wave_divider(x_center: float, y_start: float, y_end: float, t: dict) -> str:
    pts = []
    steps = 80
    for i in range(steps + 1):
        u = i / steps
        y = y_start + u * (y_end - y_start)
        x = x_center + 9.0 * math.sin(u * math.pi * 1.85 - 0.55)
        pts.append(f"{x:.1f},{y:.1f}")
    path = f'<polyline points="{" ".join(pts)}" fill="none" stroke="{t["curve_hi"]}" stroke-width="1.2" opacity="0.85"/>'
    axis = f'<line x1="{x_center}" y1="{y_start}" x2="{x_center}" y2="{y_end}" stroke="{t["curve"]}" stroke-width="0.8" stroke-dasharray="2,5"/>'
    dots = [
        f'<circle cx="{x_center + 9.0 * math.sin(u * math.pi * 1.85 - 0.55):.1f}" cy="{y_start + u * (y_end - y_start):.1f}" r="2" fill="{t["muted"]}" opacity="0.65"/>'
        for u in (0.12, 0.38, 0.65, 0.90)
    ]
    return axis + path + "".join(dots)


def build_gaussian_spark(x_right: float, y_mid: float, t: dict) -> str:
    pts = []
    steps = 60
    h = 220.0
    for i in range(steps + 1):
        u = (i / steps) * 2.0 - 1.0
        y = y_mid + u * (h / 2.0)
        amp = 22.0 * math.exp(-3.8 * u * u)
        pts.append(f"{x_right - amp:.1f},{y:.1f}")
    return f'<polyline points="{" ".join(pts)}" fill="none" stroke="{t["curve"]}" stroke-width="1" stroke-dasharray="2,3" opacity="0.8"/>'


def build_svg(theme_name: str, grid: list[list[tuple[str, float]]], stats: dict) -> str:
    t = THEMES[theme_name]
    w, h = 920, 412
    font_family = "'Cascadia Mono', 'DejaVu Sans Mono', ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"

    art_svg = render_portrait_svg(grid, t, art_x=24, art_y0=62, art_lh=14.6)
    art_cap = (
        f'<text x="182" y="{h - 14}" text-anchor="middle" font-size="10.8" fill="{t["muted"]}" xml:space="preserve">'
        f'Σ · ∇·E · ΔG · ψ · ATP · eⁱπ+1=0</text>'
    )
    divider = build_wave_divider(356.0, 54.0, h - 22.0, t)
    gauss = build_gaussian_spark(w - 18.0, h / 2.0 + 14.0, t)

    rx_base = 374.0
    ry = 68.0
    rlh = 21.0

    def x_at(row_idx: float) -> float:
        return rx_base + wave_offset(max(0.0, min(1.0, row_idx / 13.8)))

    def kv(row: float, key: str, value: str, val_color: str | None = None, width: int = 12) -> str:
        vc = val_color or t["fg"]
        xx = x_at(row)
        dot = f'<circle cx="{xx - 10:.1f}" cy="{ry + row * rlh - 4:.1f}" r="1.4" fill="{t["muted"]}" opacity="0.5"/>'
        return (
            f'{dot}<text x="{xx:.1f}" y="{ry + row * rlh:.1f}" font-size="12.4" xml:space="preserve">'
            f'<tspan fill="{t["accent"]}" font-weight="600">{html.escape(key.ljust(width))}</tspan>'
            f'<tspan fill="{t["muted"]}">: </tspan>'
            f'<tspan fill="{vc}">{html.escape(value)}</tspan></text>'
        )

    info_svg = [
        f'<text x="{x_at(0):.1f}" y="{ry:.1f}" font-size="15.5" font-weight="700" fill="{t["accent"]}" xml:space="preserve">'
        f'0G-Bhqc<tspan fill="{t["muted"]}" font-weight="400">@</tspan>github'
        f'<tspan font-size="11" fill="{t["muted"]}" font-weight="400">   x(y) = x₀ + A·sin(ωy)</tspan></text>',
        f'<text x="{x_at(0.75):.1f}" y="{ry + 17:.1f}" font-size="12" fill="{t["dot"]}" xml:space="preserve">'
        f'────────────────────────────────────────────────────────</text>',
    ]

    rows = [
        ("name", "Jihui Guo (student, curiosity-driven)", t["fg"]),
        ("uptime", f"{stats['uptime']} (since {stats['created']})", t["fg"]),
        ("focus", "LLMs · Agents · AI4S (Bio3D) · RL · ML", t["fg"]),
        ("languages", "Python · C++ · TypeScript · CUDA", t["fg"]),
        ("homepage", "https://0g-bhqc.github.io/", t["accent"]),
    ]
    for i, (k, v, c) in enumerate(rows):
        info_svg.append(kv(1.9 + i, k, v, c))

    info_svg.append(
        f'<text x="{x_at(7.0):.1f}" y="{ry + 7.1 * rlh:.1f}" font-size="12" fill="{t["dot"]}" xml:space="preserve">'
        f'── Open Source ─────────────────────────────────────────</text>'
    )

    oss_rows = [
        ("repos", f"{stats['public_repos']} public", t["fg"]),
        ("merged PRs", f"{stats['merged_upstream']} upstream ({stats['merged_detail']})", t["accent2"]),
        ("open PRs", f"{stats['open_upstream']} open ({stats['open_detail']})", t["warn"]),
        ("active", "xgboost · LMCache · USearch · gemmi · APBS", t["fg"]),
        ("flagship", "China_Tower (WebGL2) · wellsafe-cell", t["fg"]),
    ]
    for i, (k, v, c) in enumerate(oss_rows):
        info_svg.append(kv(8.25 + i, k, v, c))

    sw_x = x_at(13.5)
    sw_y = ry + 13.55 * rlh
    swatch_svg = [
        f'<rect x="{sw_x + i * 34:.1f}" y="{sw_y:.1f}" width="28" height="12" rx="2" fill="{col}" />'
        for i, col in enumerate(t["swatches"])
    ]
    swatch_svg.append(
        f'<text x="{w - 22}" y="{sw_y + 10:.1f}" text-anchor="end" font-size="10.2" fill="{t["muted"]}" xml:space="preserve">f(x) = exp(−x²)</text>'
    )

    bar_svg = (
        f'<circle cx="24" cy="24" r="5" fill="#ff5f56" opacity="0.85"/>'
        f'<circle cx="42" cy="24" r="5" fill="#ffbd2e" opacity="0.85"/>'
        f'<circle cx="60" cy="24" r="5" fill="#27c93f" opacity="0.85"/>'
        f'<text x="82" y="28" font-size="11.5" fill="{t["muted"]}" xml:space="preserve">~/0G-Bhqc — neofetch --science --wave</text>'
        f'<text x="{w - 22}" y="28" text-anchor="end" font-size="11" fill="{t["muted"]}" xml:space="preserve">synced {stats["today"]}</text>'
        f'<line x1="1" y1="40" x2="{w - 1}" y2="40" stroke="{t["border"]}" stroke-width="1"/>'
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="0G-Bhqc Science-Symbol Wave Neofetch Card ({theme_name})">
  <style>
    text {{ font-family: {font_family}; }}
  </style>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  {bar_svg}
  {art_svg}
  {art_cap}
  {divider}
  {gauss}
  {"".join(info_svg)}
  {"".join(swatch_svg)}
</svg>
'''


def main() -> None:
    stats = fetch_stats()
    grid = build_symbol_grid(AVATAR_PATH)
    for mode in ("dark", "light"):
        (ROOT / f"{mode}_mode.svg").write_text(build_svg(mode, grid, stats), encoding="utf-8")
    print(f"Updated cards: {stats}")


if __name__ == "__main__":
    main()
