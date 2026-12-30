#!/usr/bin/env python3
"""Generate the static profile SVGs for Dirfiks3 from GitHub data only.

Outputs:
  assets/studio.svg
  assets/stats.svg
  assets/languages.svg
  assets/commits.svg

Only the Python standard library is used. Rendered cards contain no remote
images, web fonts, scripts, or third-party badge URLs.

Usage:
  GITHUB_TOKEN=... python3 scripts/generate_profile.py
"""

from __future__ import annotations

import html
import json
import math
import os
import re
import sys
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
API = "https://api.github.com"
USER = "Dirfiks3"
FEATURED_REPOS = ("VoidVault",)
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
UA = "Dirfiks3-profile-generator/2.0"

SANS = "system-ui,-apple-system,'Segoe UI',Roboto,'Helvetica Neue',Arial,sans-serif"
MONO = "ui-monospace,'SFMono-Regular',Menlo,Consolas,'Liberation Mono','Courier New',monospace"

STACK_TEXT = "Rust · C · Assembly · TypeScript · Slint · Tauri v2 · local-first"
ENV_TEXT = "Fedora Workstation 45 + crDroid (Nothing Phone 3a)"

DARK = {
    "bg": "#000000",
    "surface": "#111111",
    "raised": "#1a1a1a",
    "border": "#222222",
    "line": "#333333",
    "display": "#ffffff",
    "primary": "#e8e8e8",
    "secondary": "#999999",
    "dim": "#666666",
    "accent": "#d71921",
    "ok": "#4a9e5c",
}

LIGHT = {
    "bg": "#f5f5f5",
    "surface": "#ffffff",
    "raised": "#f0f0f0",
    "border": "#e8e8e8",
    "line": "#cccccc",
    "display": "#000000",
    "primary": "#1a1a1a",
    "secondary": "#666666",
    "dim": "#999999",
    "accent": "#d71921",
    "ok": "#2f7d43",
}

# 5x7 glyphs for the font-independent dot-matrix headline.
DOT_GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01111", "10000", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "J": ("00111", "00010", "00010", "00010", "10010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01110", "10001", "10000", "01110", "00001", "10001", "01110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
}


# ---------------------------------------------------------------------------
# GitHub data (stdlib only)
# ---------------------------------------------------------------------------

def log(message: str) -> None:
    print(f"[profile] {message}", file=sys.stderr)


def http_json(url: str, *, token: str | None = None,
              payload: dict[str, Any] | None = None,
              timeout: int = 25) -> tuple[Any, dict[str, str]]:
    if not url.startswith(API + "/"):
        raise ValueError("Refusing non-GitHub API URL")
    headers = {
        "User-Agent": UA,
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    auth = TOKEN if token is None else token
    if auth:
        headers["Authorization"] = f"Bearer {auth}"
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = json.loads(response.read().decode("utf-8"))
        return body, {k.lower(): v for k, v in response.headers.items()}


def gh(path: str, **kwargs: Any) -> tuple[Any, dict[str, str]]:
    return http_json(f"{API}{path}", **kwargs)


def user_info() -> dict[str, Any]:
    try:
        body, _ = gh(f"/users/{USER}")
        return body if isinstance(body, dict) else {}
    except Exception as exc:  # noqa: BLE001 - static fallback is intentional
        log(f"user fallback: {exc}")
        return {"public_repos": 0, "followers": 0}


def repositories() -> list[dict[str, Any]]:
    repos: list[dict[str, Any]] = []
    try:
        for page in range(1, 4):
            body, _ = gh(f"/users/{USER}/repos?per_page=100&page={page}&type=owner&sort=updated")
            if not isinstance(body, list):
                break
            repos.extend(item for item in body if isinstance(item, dict))
            if len(body) < 100:
                break
    except Exception as exc:  # noqa: BLE001
        log(f"repositories fallback: {exc}")
    return [
        repo for repo in repos
        if not repo.get("fork") and not repo.get("archived") and not repo.get("private")
    ]


def language_stats(repos: list[dict[str, Any]]) -> list[dict[str, Any]]:
    totals: dict[str, int] = {}
    for repo in repos[:12]:
        url = repo.get("languages_url") or ""
        if url.startswith(API + "/"):
            try:
                body, _ = http_json(url)
                if isinstance(body, dict):
                    for name, size in body.items():
                        totals[name] = totals.get(name, 0) + max(0, int(size or 0))
                    continue
            except Exception as exc:  # noqa: BLE001 - fall back to primary language
                log(f"languages fallback for {repo.get('name')}: {exc}")
        lang = repo.get("language")
        if lang:
            totals[lang] = totals.get(lang, 0) + 1

    total = sum(totals.values())
    rows = [
        {"name": name, "bytes": size, "percent": size / total * 100 if total else 0.0}
        for name, size in totals.items() if size > 0
    ]
    rows.sort(key=lambda row: row["bytes"], reverse=True)
    return rows


def recent_commits(repos: list[dict[str, Any]]) -> tuple[list[dict[str, str]], int]:
    """Return (latest commits newest-first, exact indexed commit count)."""
    rows: list[dict[str, str]] = []
    total_count = 0
    # Keep newest-first push order after promoting featured repositories.
    ordered = sorted(
        repos,
        key=lambda r: str(r.get("pushed_at") or ""),
        reverse=True,
    )
    featured_first = [r for r in ordered if r.get("name") in FEATURED_REPOS]
    rest = [r for r in ordered if r.get("name") not in FEATURED_REPOS]
    for repo in (featured_first + rest)[:12]:
        full = repo.get("full_name")
        if not full:
            continue
        try:
            body, headers = gh(f"/repos/{full}/commits?author={USER}&per_page=100")
            if not isinstance(body, list):
                continue
            match = re.search(r'[?&]page=(\d+)>; rel="last"', headers.get("link", ""))
            total_count += int(match.group(1)) if match else len(body)
            for item in body:
                commit = item.get("commit") or {}
                author = commit.get("author") or {}
                date = author.get("date") or (commit.get("committer") or {}).get("date") or ""
                message = (commit.get("message") or "").splitlines()[0]
                rows.append({
                    "repo": str(repo.get("name") or full),
                    "sha": str(item.get("sha") or ""),
                    "msg": message,
                    "date": str(date),
                })
        except Exception as exc:  # noqa: BLE001 - one repo must not break the log
            log(f"commits fallback for {repo.get('name')}: {exc}")
    rows.sort(key=lambda row: row["date"], reverse=True)
    return rows, total_count


def repo_card_data(repos: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_name = {str(repo.get("name", "")).lower(): repo for repo in repos}
    cards: list[dict[str, Any]] = []
    for name in FEATURED_REPOS:
        repo = by_name.get(name.lower())
        if repo is None:
            try:
                repo, _ = gh(f"/repos/{USER}/{name}")
            except Exception:  # noqa: BLE001
                repo = {}
        fallback_desc = (
            "Local password and 2FA manager. Rust + Slint."
            if name == "VoidVault" else "Local-first repository."
        )
        cards.append({
            "name": name,
            "description": repo.get("description") or fallback_desc,
            "language": repo.get("language") or "—",
            "stars": int(repo.get("stargazers_count") or 0),
        })
    return cards


def relative_time(iso: str) -> str:
    try:
        stamp = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        now = datetime.now(stamp.tzinfo) if stamp.tzinfo else datetime.now()
        seconds = max(0, int((now - stamp).total_seconds()))
        if seconds < 60:
            return "now"
        if seconds < 3600:
            return f"{seconds // 60}m ago"
        if seconds < 86400:
            return f"{seconds // 3600}h ago"
        if seconds < 86400 * 30:
            return f"{seconds // 86400}d ago"
        return stamp.strftime("%Y-%m-%d")
    except Exception:  # noqa: BLE001
        return ""


def fmt_bytes(value: int) -> str:
    size = float(value)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{int(size)} B" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} GB"


# ---------------------------------------------------------------------------
# SVG primitives: local fonts, flat monochrome tokens, vector dot-matrix type
# ---------------------------------------------------------------------------

def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def n(value: float | int) -> str:
    out = f"{float(value):.2f}".rstrip("0").rstrip(".")
    return "0" if out in ("", "-0") else out


def est_width(value: str, size: float, family: str = "sans",
              tracking: float = 0.0) -> float:
    """Conservative pixel-width estimate for local system font fallbacks."""
    total = 0.0
    for ch in value:
        if family == "mono":
            factor = 0.62
        elif ch in "iljI.,'|!:;`":
            factor = 0.32
        elif ch in "frt()[]{}-/\\ ":
            factor = 0.40
        elif ch in "MW@%":
            factor = 1.02
        elif ch in "mw&":
            factor = 0.95
        elif ch.isupper():
            factor = 0.78
        else:
            factor = 0.58
        total += size * factor
    return (total + max(0, len(value) - 1) * tracking) * 1.03


def fit_text(value: Any, max_width: float, *, size: float,
             family: str = "sans", tracking: float = 0.0) -> str:
    clean = re.sub(r"\s+", " ", str(value or "")).strip()
    if est_width(clean, size, family, tracking) <= max_width:
        return clean
    out: list[str] = []
    for ch in clean:
        if est_width("".join(out) + ch + "…", size, family, tracking) > max_width:
            break
        out.append(ch)
    return ("".join(out).rstrip() + "…") if out else "…"


def wrap_lines(value: Any, max_width: float, *, size: float,
               max_lines: int = 2, family: str = "sans") -> list[str]:
    clean = re.sub(r"\s+", " ", str(value or "")).strip()
    if not clean:
        return []
    words = clean.split(" ")
    lines: list[str] = []
    index = 0
    while index < len(words) and len(lines) < max_lines:
        current = words[index]
        index += 1
        while index < len(words) and est_width(
            f"{current} {words[index]}", size, family
        ) <= max_width:
            current += " " + words[index]
            index += 1
        if index < len(words) and len(lines) == max_lines - 1:
            current = " ".join([current, *words[index:]])
            index = len(words)
        lines.append(fit_text(current, max_width, size=size, family=family))
    return lines


def theme_css() -> str:
    rules: list[str] = []
    light_rules: list[str] = []
    for token, color in DARK.items():
        rules.append(f".fill-{token}{{fill:{color}}}")
        rules.append(f".stroke-{token}{{stroke:{color}}}")
        light_rules.append(f".fill-{token}{{fill:{LIGHT[token]}}}")
        light_rules.append(f".stroke-{token}{{stroke:{LIGHT[token]}}}")
    rules.append(f".sans{{font-family:{SANS}}}.mono{{font-family:{MONO}}}")
    return ("<style>" + "".join(rules)
            + "@media (prefers-color-scheme: light){"
            + "".join(light_rules) + "}</style>")


def svg_open(uid: str, title: str, desc: str, height: int) -> list[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" '
        f'viewBox="0 0 900 {height}" role="img" aria-labelledby="{uid}-title {uid}-desc">',
        f'<title id="{uid}-title">{esc(title)}</title>',
        f'<desc id="{uid}-desc">{esc(desc)}</desc>',
        "<defs>",
        theme_css(),
        f'<pattern id="{uid}-dots" width="16" height="16" patternUnits="userSpaceOnUse">'
        f'<circle cx="2" cy="2" r="0.9" fill="{DARK["line"]}" class="fill-line"/>'
        "</pattern>",
        "</defs>",
        rect(0, 0, 900, height, "bg"),
        f'<rect width="900" height="{height}" fill="url(#{uid}-dots)" opacity="0.18"/>',
    ]


def rect(left: float, top: float, width: float, height: float, tone: str = "surface",
         *, stroke: str | None = None, rx: float = 0, opacity: float | None = None) -> str:
    classes = []
    fill = DARK.get(tone, tone)
    if tone in DARK:
        classes.append(f"fill-{tone}")
    attrs = [
        f'x="{n(left)}"', f'y="{n(top)}"', f'width="{n(width)}"', f'height="{n(height)}"',
        f'fill="{esc(fill)}"',
    ]
    if stroke:
        attrs.extend([f'stroke="{DARK[stroke]}"', f'stroke-width="1"'])
        classes.append(f"stroke-{stroke}")
    if rx:
        attrs.append(f'rx="{n(rx)}"')
    if opacity is not None:
        attrs.append(f'opacity="{n(opacity)}"')
    if classes:
        attrs.append(f'class="{" ".join(classes)}"')
    return "<rect " + " ".join(attrs) + "/>"


def line(x1: float, y1: float, x2: float, y2: float, tone: str = "border") -> str:
    return (f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" '
            f'stroke="{DARK[tone]}" stroke-width="1" class="stroke-{tone}"/>')


def circle(cx: float, cy: float, radius: float, tone: str = "display",
           opacity: float | None = None) -> str:
    extra = f' opacity="{n(opacity)}"' if opacity is not None else ""
    return (f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(radius)}" '
            f'fill="{DARK[tone]}" class="fill-{tone}"{extra}/>')


def text(left: float, top: float, value: Any, *, size: float = 14,
         tone: str = "primary", family: str = "sans", weight: int = 400,
         anchor: str = "start", tracking: float | None = None) -> str:
    font = MONO if family == "mono" else SANS
    attrs = [
        f'x="{n(left)}"', f'y="{n(top)}"', f'font-family="{esc(font)}"',
        f'font-size="{n(size)}"', f'fill="{DARK[tone]}"', f'font-weight="{weight}"',
        f'text-anchor="{anchor}"', f'class="{family} fill-{tone}"',
    ]
    if tracking is not None:
        attrs.append(f'letter-spacing="{n(tracking)}"')
    return "<text " + " ".join(attrs) + f">{esc(value)}</text>"


def label(left: float, top: float, value: Any, tone: str = "secondary",
          anchor: str = "start") -> str:
    return text(left, top, value, size=11, tone=tone, family="mono",
                anchor=anchor, tracking=1.0)


def dot_matrix(value: str, left: float, top: float, *, pitch: float = 10,
               radius: float = 3.1, tone: str = "display") -> list[str]:
    out: list[str] = []
    for char_index, char in enumerate(value.upper()):
        glyph = DOT_GLYPHS.get(char)
        if not glyph:
            continue
        for row_index, row_bits in enumerate(glyph):
            for col_index, bit in enumerate(row_bits):
                if bit == "1":
                    cx = left + (char_index * 6 + col_index) * pitch + pitch / 2
                    cy = top + row_index * pitch + pitch / 2
                    out.append(circle(cx, cy, radius, tone))
    return out


def footer(p: list[str], left_text: str, y: float = 338) -> None:
    p.append(line(40, y - 20, 860, y - 20, "border"))
    p.append(label(40, y, left_text, "dim"))
    p.append(label(860, y, "STATIC SVG", "dim", anchor="end"))


# ---------------------------------------------------------------------------
# Card renderers
# ---------------------------------------------------------------------------

def render_studio(commits: list[dict[str, str]]) -> str:
    """Render assets/studio.svg from commit data and static profile facts."""
    rows = commits[:4]
    p = svg_open(
        "studio",
        "Slasher — local-first profile",
        f"Stack: {STACK_TEXT}. Environment: {ENV_TEXT}. Recent GitHub commits.",
        360,
    )

    # Primary layer: dot-matrix identity built entirely from circles.
    p.append(label(40, 34, "DIRFIKS3"))
    p.append(circle(156, 30, 4, "accent"))
    p.append(label(168, 34, "LOCAL-FIRST"))
    p.append(label(492, 34, "01", "dim", anchor="end"))
    p.extend(dot_matrix("SLASHER", 40, 64, pitch=10, radius=3.2))

    # Secondary layer: honest project stack and explicit working environment.
    p.append(text(40, 172, "Rust · C · Assembly · TypeScript", size=18, weight=500))
    p.append(text(40, 200, "Slint · Tauri v2 · local-first", size=18))
    p.append(label(40, 240, "ENVIRONMENT", "dim"))
    p.append(text(40, 262, ENV_TEXT, size=14, family="mono"))

    # Asymmetric right rail: recent public commit telemetry, no boxed cards.
    p.append(line(524, 32, 524, 328, "border"))
    p.append(label(556, 34, "RECENT COMMITS"))
    p.append(label(860, 34, f"{len(rows):02d}", "dim", anchor="end"))
    if rows:
        for index, commit in enumerate(rows):
            top = 78 + index * 58
            sha = (commit.get("sha") or "")[:7]
            when = relative_time(commit.get("date") or "").upper()
            when_w = est_width(when, 11, "mono", 0.4)
            meta = fit_text(
                f"{commit.get('repo') or 'repo'} · {sha}",
                304 - when_w - 16, size=11, family="mono", tracking=0.4,
            )
            msg = fit_text(commit.get("msg") or "commit", 304, size=14)
            p.append(text(556, top, meta, size=11, family="mono",
                          tone="secondary", tracking=0.4))
            p.append(text(860, top, when, size=11, family="mono", tone="dim",
                          anchor="end", tracking=0.4))
            p.append(text(556, top + 24, msg, size=14, tone="primary"))
            if index < len(rows) - 1:
                p.append(line(556, top + 40, 860, top + 40, "border"))
    else:
        p.append(label(556, 92, "[OFFLINE]", "accent"))
        p.append(text(556, 118, "Commit data unavailable.", size=14, tone="secondary"))

    p.append(line(40, 308, 492, 308, "border"))
    p.append(label(40, 330, "NO EXTERNAL ASSETS", "dim"))
    p.append(label(860, 330, "GITHUB DATA ONLY", "dim", anchor="end"))
    p.append("</svg>")
    return "".join(p)


def render_stats(user: dict[str, Any], repos: list[dict[str, Any]],
                 cards: list[dict[str, Any]], commits: int) -> str:
    public_repos = int(user.get("public_repos") or len(repos))
    total_stars = sum(int(repo.get("stargazers_count") or 0) for repo in repos)
    followers = int(user.get("followers") or 0)

    p = svg_open(
        "stats",
        "Dirfiks3 GitHub metrics",
        "Indexed commit count, public repositories, stars, followers, and VoidVault.",
        360,
    )
    p.append(label(40, 34, "GITHUB / OVERVIEW"))
    p.append(label(860, 34, "INDEX / 02", "dim", anchor="end"))
    p.append(line(40, 52, 860, 52, "border"))

    p.append(label(40, 88, "COMMITS / INDEXED"))
    p.append(text(40, 148, f"{commits:,}", size=48, family="mono",
                  tone="display", weight=500))
    p.append(label(40, 176, f"@{USER}", "dim"))

    metrics = [
        ("PUBLIC REPOS", public_repos),
        ("STARS", total_stars),
        ("FOLLOWERS", followers),
    ]
    for index, (name, value) in enumerate(metrics):
        left = 400 + index * 156
        p.append(label(left, 88, name, "secondary"))
        p.append(text(left, 142, f"{value:,}", size=16, family="mono",
                      tone="primary", weight=500))
        p.append(rect(left, 158, 24, 2, "display"))

    p.append(line(40, 202, 860, 202, "border"))
    if cards:
        card = cards[0]
        p.append(label(40, 230, "FEATURED PROJECT"))
        p.append(label(860, 230, str(card["language"]).upper(), "secondary", anchor="end"))
        p.append(text(40, 258, card["name"], size=16, weight=500, tone="display"))
        wrapped = wrap_lines(card["description"], 760, size=11, family="sans", max_lines=2)
        for line_index, row in enumerate(wrapped):
            p.append(text(40, 280 + line_index * 16, row, size=11, family="sans",
                          tone="secondary"))
        p.append(text(860, 258, f"STARS {int(card['stars']):,}", size=11, family="mono",
                      tone="primary", anchor="end", tracking=0.6))

    footer(p, "LOCAL-FIRST · SMALL INSPECTABLE TOOLS")
    p.append("</svg>")
    return "".join(p)


def segment_counts(rows: list[dict[str, Any]], count: int = 48) -> list[int]:
    weights = [max(0.0, float(row["percent"])) for row in rows]
    total = sum(weights)
    if total <= 0:
        return [0] * len(rows)
    raw = [weight / total * count for weight in weights]
    base = [int(math.floor(value)) for value in raw]
    remainder = count - sum(base)
    order = sorted(range(len(raw)), key=lambda i: raw[i] - base[i], reverse=True)
    for index in order[:remainder]:
        base[index] += 1
    return base


def render_languages(rows: list[dict[str, Any]], repo_count: int) -> str:
    total_bytes = sum(int(row["bytes"]) for row in rows)
    if len(rows) > 7:
        rest = rows[7:]
        display = rows[:7] + [{
            "name": "Other",
            "bytes": sum(int(row["bytes"]) for row in rest),
            "percent": sum(float(row["percent"]) for row in rest),
        }]
    else:
        display = list(rows)
    max_pct = max((float(row["percent"]) for row in display), default=0.0) or 1.0
    opacities = (1.0, 0.8, 0.64, 0.5, 0.38, 0.28, 0.2, 0.14)

    p = svg_open(
        "languages",
        "Language distribution by code bytes",
        "Monochrome segmented distribution of language bytes from GitHub public repositories.",
        360,
    )
    p.append(label(40, 34, "LANGUAGE MAP / BY BYTES"))
    p.append(label(860, 34, f"{repo_count} INDEXED REPOS", "dim", anchor="end"))
    p.append(line(40, 52, 860, 52, "border"))

    p.append(label(40, 88, "PRIMARY LANGUAGE"))
    if display:
        p.append(text(40, 148, f"{float(display[0]['percent']):.1f}%", size=48,
                      family="mono", tone="display", weight=500))
        p.append(text(40, 176, fit_text(display[0]["name"], 330, size=14), size=14, weight=500))
    else:
        p.append(text(40, 142, "—", size=48, family="mono", tone="display"))
        p.append(text(40, 176, "[NO DATA]", size=14, family="mono", tone="secondary"))

    p.append(label(400, 88, "TOTAL INDEXED"))
    p.append(text(400, 118, fmt_bytes(total_bytes), size=14, family="mono",
                  weight=500))
    p.append(label(680, 88, "LANGUAGES"))
    p.append(text(680, 118, f"{len(rows):02d}", size=14, family="mono", weight=500))

    # Signature segmented bar: 48 discrete square blocks with 2px gaps.
    left, top, total_width, gap = 40.0, 196.0, 820.0, 2.0
    block_width = (total_width - gap * 47) / 48
    allocations = segment_counts(display, 48)
    cursor = 0
    for band_index, count in enumerate(allocations):
        opacity = opacities[min(band_index, len(opacities) - 1)]
        for _ in range(count):
            x_pos = left + cursor * (block_width + gap)
            p.append(rect(x_pos, top, block_width, 16, "display", opacity=opacity))
            cursor += 1
    if cursor < 48:
        for index in range(cursor, 48):
            x_pos = left + index * (block_width + gap)
            p.append(rect(x_pos, top, block_width, 16, "border"))

    for index, row in enumerate(display[:8]):
        col, line_index = divmod(index, 4)
        x_pos = 40.0 if col == 0 else 450.0
        y_pos = 242 + line_index * 22
        pct = float(row["percent"])
        opacity = opacities[min(index, len(opacities) - 1)]
        for tick in range(3):
            p.append(rect(x_pos + tick * 5, y_pos - 8, 4, 8, "display", opacity=opacity))
        p.append(text(x_pos + 24, y_pos, fit_text(row["name"], 124, size=11), size=11,
                      tone="primary" if index < 2 else "secondary",
                      weight=500 if index == 0 else 400))
        p.append(rect(x_pos + 160, y_pos - 5, 130, 4, "border"))
        fill_width = pct / max_pct * 130 if pct > 0 else 0
        if fill_width:
            p.append(rect(x_pos + 160, y_pos - 5, max(2.0, fill_width), 4, "display",
                          opacity=opacity))
        p.append(text(x_pos + 342, y_pos, f"{pct:.1f}%", size=11, family="mono",
                      tone="primary", anchor="end"))
        p.append(text(x_pos + 410, y_pos, fmt_bytes(int(row["bytes"])), size=11,
                      family="mono", tone="dim", anchor="end"))

    footer(p, "GITHUB LANGUAGE BYTES · NUMERIC PRECISION")
    p.append("</svg>")
    return "".join(p)


def render_commits(commits: list[dict[str, str]]) -> str:
    rows = commits[:6]
    p = svg_open(
        "commits",
        "Recent GitHub commits",
        "Latest public commits across indexed non-fork repositories for Dirfiks3.",
        360,
    )
    p.append(label(40, 34, "COMMIT LOG / RECENT"))
    p.append(label(860, 34, f"LAST {len(rows):02d}", "dim", anchor="end"))
    p.append(line(40, 52, 860, 52, "border"))
    p.append(label(40, 76, f"@{USER} · PUBLIC NON-FORK REPOS", "secondary"))
    p.append(label(860, 76, "NEWEST FIRST", "dim", anchor="end"))

    if rows:
        first_cy = 106
        last_cy = first_cy + (len(rows) - 1) * 35
        p.append(line(48, first_cy, 48, last_cy, "line"))
        for index, commit in enumerate(rows):
            cy = first_cy + index * 35
            p.append(rect(44, cy - 4, 8, 8, "display" if index == 0 else "secondary",
                          opacity=1.0 if index < 3 else 0.65))
            sha = (commit.get("sha") or "")[:7]
            when = relative_time(commit.get("date") or "").upper()
            when_w = est_width(when, 11, "mono", 0.3)
            meta = fit_text(
                f"{commit.get('repo') or 'repo'} · {sha}",
                860 - 68 - when_w - 16, size=11, family="mono", tracking=0.3,
            )
            msg = fit_text(commit.get("msg") or "commit", 860 - 68 - when_w - 24, size=14)
            p.append(text(68, cy - 3, meta, size=11, family="mono",
                          tone="secondary", tracking=0.3))
            p.append(text(860, cy - 3, when, size=11, family="mono", tone="dim",
                          anchor="end", tracking=0.3))
            p.append(text(68, cy + 14, msg,
                          size=14, tone="primary" if index == 0 else "secondary"))
            if index < len(rows) - 1:
                p.append(line(68, cy + 25, 860, cy + 25, "border"))
    else:
        p.append(label(40, 124, "[OFFLINE]", "accent"))
        p.append(text(40, 150, "Commit data unavailable. Run the update workflow.",
                      size=14, tone="secondary"))

    footer(p, "GITHUB REST API · SERVER-SIDE FETCH")
    p.append("</svg>")
    return "".join(p)


def main() -> int:
    ASSETS.mkdir(parents=True, exist_ok=True)
    log(f"GitHub token: {'present' if TOKEN else 'absent (public REST fallback)'}")

    user = user_info()
    repos = repositories()
    language_rows = language_stats(repos)
    all_commits, commit_total = recent_commits(repos)
    cards = repo_card_data(repos)

    log(f"indexed repos: {len(repos)}, commits: {commit_total}, "
        f"recent log rows: {len(all_commits)}, languages: {len(language_rows)}")

    outputs = {
        "studio.svg": render_studio(all_commits[:8]),
        "stats.svg": render_stats(user, repos, cards, commit_total),
        "languages.svg": render_languages(language_rows, len(repos)),
        "commits.svg": render_commits(all_commits),
    }
    for filename, content in outputs.items():
        (ASSETS / filename).write_text(content, encoding="utf-8")
    log("wrote " + ", ".join(f"assets/{name}" for name in outputs))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
