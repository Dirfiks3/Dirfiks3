#!/usr/bin/env python3
"""Generate the live pixel-art profile SVGs for Dirfiks3.

Data sources (all free, no third-party accounts):
  * Open-Meteo  - current weather for Zelenodolsk (no API key)
  * GitHub REST - user, repositories, languages and recent commits
  * GitHub GQL  - contribution calendar (only when GITHUB_TOKEN is present)

The script only uses the Python standard library. It writes:
  assets/studio.svg
  assets/stats.svg
  assets/languages.svg
  assets/commits.svg

Usage:
  GITHUB_TOKEN=... python3 scripts/generate_profile.py
"""

from __future__ import annotations

import html
import json
import os
import re
import sys
import textwrap
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
USER = "Dirfiks3"
LAT, LON = 55.85, 48.52
CITY = "ZELENODOLSK"
MOSCOW = timezone(timedelta(hours=3))
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
UA = "Dirfiks3-profile-generator/1.0"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

MAIN_REPOS = ["VoidVault", "VoidTweaker", "voidcode", "Dirfiks3"]
STACK = ["Rust", "TypeScript", "C", "Assembly", "Python", "JavaScript", "Shell"]

LANG_STYLE: dict[str, tuple[str, str]] = {
    "Rust": ("#d97757", "RUST"),
    "TypeScript": ("#3178c6", "TS"),
    "C": ("#7f8ea3", "C"),
    "Assembly": ("#b58cff", "ASM"),
    "Python": ("#f2c94c", "PY"),
    "JavaScript": ("#e8d44d", "JS"),
    "Shell": ("#65d6a0", "SH"),
    "HTML": ("#e06c4f", "HTML"),
    "CSS": ("#5b8dd9", "CSS"),
    "Kotlin": ("#b072e8", "KT"),
    "Lua": ("#6c8cff", "LUA"),
    "Luau": ("#00a2ff", "LUAU"),
    "MDX": ("#fcb32c", "MDX"),
    "Nix": ("#7e7eff", "NIX"),
    "PowerShell": ("#4f8cc9", "PS"),
    "Dockerfile": ("#4f7fa8", "DOCKER"),
    "C++": ("#f34b7d", "C++"),
}

LANG_COLOR = {name: style[0] for name, style in LANG_STYLE.items()}


def lang_color(name: str) -> str:
    return LANG_COLOR.get(name, "#7f8ea3")

WMO = {
    0: ("CLEAR", "clear"),
    1: ("MAINLY CLEAR", "partly"),
    2: ("PARTLY CLOUDY", "partly"),
    3: ("OVERCAST", "cloudy"),
    45: ("FOG", "fog"),
    48: ("RIME FOG", "fog"),
    51: ("LIGHT DRIZZLE", "rain"),
    53: ("DRIZZLE", "rain"),
    55: ("HEAVY DRIZZLE", "rain"),
    56: ("FREEZING DRIZZLE", "rain"),
    57: ("FREEZING DRIZZLE", "rain"),
    61: ("LIGHT RAIN", "rain"),
    63: ("RAIN", "rain"),
    65: ("HEAVY RAIN", "rain"),
    66: ("FREEZING RAIN", "rain"),
    67: ("FREEZING RAIN", "rain"),
    71: ("LIGHT SNOW", "snow"),
    73: ("SNOW", "snow"),
    75: ("HEAVY SNOW", "snow"),
    77: ("SNOW GRAINS", "snow"),
    80: ("LIGHT SHOWERS", "rain"),
    81: ("SHOWERS", "rain"),
    82: ("HEAVY SHOWERS", "rain"),
    85: ("SNOW SHOWERS", "snow"),
    86: ("HEAVY SNOW SHOWERS", "snow"),
    95: ("THUNDERSTORM", "storm"),
    96: ("THUNDER + HAIL", "storm"),
    99: ("THUNDER + HAIL", "storm"),
}


def log(msg: str) -> None:
    print(f"[profile] {msg}", file=sys.stderr)


def x(value: Any) -> str:
    """XML-escape any value."""
    return html.escape(str(value), quote=True)


def trunc(value: Any, limit: int) -> str:
    text = re.sub(r"\s+", " ", str(value or "")).strip()
    if len(text) <= limit:
        return text
    return text[: max(1, limit - 1)].rstrip() + "…"


def http_json(url: str, *, token: str | None = None, accept: str | None = None,
              payload: dict[str, Any] | None = None, timeout: int = 25) -> tuple[Any, dict[str, str]]:
    headers = {"User-Agent": UA, "Accept": accept or "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = json.loads(resp.read().decode("utf-8"))
        return body, {k.lower(): v for k, v in resp.headers.items()}


def weather() -> dict[str, Any]:
    fallback = {
        "time": datetime.now(MOSCOW).strftime("%Y-%m-%dT%H:%M"),
        "temperature_2m": 0.0,
        "is_day": 0,
        "weather_code": 3,
        "cloud_cover": 100,
        "precipitation": 0.0,
        "wind_speed_10m": 0.0,
        "relative_humidity_2m": 0,
    }
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={LAT}&longitude={LON}"
        "&current=temperature_2m,is_day,weather_code,cloud_cover,precipitation,"
        "wind_speed_10m,relative_humidity_2m&timezone=Europe%2FMoscow"
    )
    try:
        body, _ = http_json(url)
        current = body.get("current") or {}
        merged = dict(fallback)
        merged.update({k: v for k, v in current.items() if v is not None})
        return merged
    except Exception as exc:  # noqa: BLE001 - network fallback is intentional
        log(f"weather fallback: {exc}")
        return fallback


def gh(path: str, *, token: str | None = None, accept: str | None = None,
       payload: dict[str, Any] | None = None) -> tuple[Any, dict[str, str]]:
    return http_json(f"https://api.github.com{path}", token=token or TOKEN,
                     accept=accept, payload=payload)


def user_info() -> dict[str, Any]:
    try:
        body, _ = gh(f"/users/{USER}")
        return body
    except Exception as exc:  # noqa: BLE001
        log(f"user fallback: {exc}")
        return {"public_repos": 0, "followers": 0}


def repositories() -> list[dict[str, Any]]:
    repos: list[dict[str, Any]] = []
    page = 1
    try:
        while page <= 3:
            body, _ = gh(f"/users/{USER}/repos?per_page=100&page={page}&type=owner&sort=updated")
            if not isinstance(body, list):
                break
            repos.extend(body)
            if len(body) < 100:
                break
            page += 1
    except Exception as exc:  # noqa: BLE001
        log(f"repositories fallback: {exc}")
    return repos


def language_stats(repos: list[dict[str, Any]]) -> tuple[list[str], list[dict[str, Any]]]:
    """Aggregate bytes per language across every owned repository."""
    totals: dict[str, int] = {}
    for repo in repos[:30]:
        url = repo.get("languages_url")
        if url:
            try:
                body, _ = http_json(url, token=TOKEN)
                if isinstance(body, dict):
                    for name, size in body.items():
                        totals[name] = totals.get(name, 0) + int(size or 0)
            except Exception:  # noqa: BLE001 - optional decoration
                pass
        lang = repo.get("language")
        if lang and lang not in totals:
            totals[lang] = 1
    total = sum(totals.values())
    rows = [
        {"name": name, "bytes": size,
         "percent": (size / total * 100) if total else 0.0,
         "color": lang_color(name)}
        for name, size in totals.items()
    ]
    rows.sort(key=lambda row: row["bytes"], reverse=True)

    found = set(totals)
    # The five spine languages are always present; the sixth slot follows real data.
    curated = ["Rust", "TypeScript", "C", "Assembly", "Python"]
    ordered = [lang for lang in curated if lang in found]
    for lang in curated:
        if lang not in ordered:
            ordered.append(lang)
    for lang in STACK:
        if lang not in ordered and len(ordered) < 6:
            ordered.append(lang)
    return ordered[:6], rows


def recent_commits(repos: list[dict[str, Any]]) -> list[dict[str, str]]:
    rows: list[dict[str, Any]] = []
    for repo in repos[:10]:
        full = repo.get("full_name")
        if not full:
            continue
        try:
            body, _ = gh(f"/repos/{full}/commits?author={USER}&per_page=100")
            if not isinstance(body, list):
                continue
            for item in body:
                commit = item.get("commit") or {}
                author = commit.get("author") or {}
                date = author.get("date") or (commit.get("committer") or {}).get("date") or ""
                message = (commit.get("message") or "").splitlines()[0]
                rows.append({
                    "repo": repo.get("name") or full,
                    "sha": item.get("sha") or "",
                    "msg": message,
                    "date": date,
                })
        except Exception:  # noqa: BLE001 - one broken repo should not break the log
            continue
    rows.sort(key=lambda r: r.get("date") or "", reverse=True)
    return rows


def total_commits(repos: list[dict[str, Any]]) -> int:
    total = 0
    for repo in repos:
        full = repo.get("full_name")
        if not full or repo.get("fork"):
            continue
        try:
            body, headers = gh(f"/repos/{full}/commits?author={USER}&per_page=1")
            link = headers.get("link", "")
            match = re.search(r'[?&]page=(\d+)>; rel="last"', link)
            if match:
                total += int(match.group(1))
            elif isinstance(body, list):
                total += len(body)
        except urllib.error.HTTPError as exc:
            if exc.code not in (404, 409, 422):
                log(f"commit count {full}: HTTP {exc.code}")
        except Exception as exc:  # noqa: BLE001
            log(f"commit count {full}: {exc}")
    return total


def streak_from_days(days: list[dict[str, Any]]) -> tuple[int, int]:
    counts = {str(d["date"]): int(d["count"]) for d in days if d.get("date")}
    today = datetime.now(MOSCOW).date()
    cursor = today
    if counts.get(cursor.isoformat(), 0) == 0:
        cursor -= timedelta(days=1)
    current = 0
    while counts.get(cursor.isoformat(), 0) > 0:
        current += 1
        cursor -= timedelta(days=1)
    best = run = 0
    for day in sorted(days, key=lambda d: str(d.get("date"))):
        if int(day.get("count") or 0) > 0:
            run += 1
            best = max(best, run)
        else:
            run = 0
    return current, best


def commit_date_fallback(rows: list[dict[str, str]]) -> dict[str, Any]:
    counter: dict[str, int] = {}
    for row in rows:
        day = str(row.get("date") or "")[:10]
        if day:
            counter[day] = counter.get(day, 0) + 1
    days = [{"date": day, "count": count} for day, count in sorted(counter.items())]
    current, best = streak_from_days(days)
    return {"total": len(rows), "current": current, "best": best, "days": days}


def contributions() -> dict[str, Any]:
    result = {"total": 0, "current": 0, "best": 0, "days": []}
    if not TOKEN:
        return result
    query = """
    query($login:String!){
      user(login:$login){
        contributionsCollection{
          totalCommitContributions
          contributionCalendar{
            totalContributions
            weeks{ contributionDays{ date contributionCount } }
          }
        }
      }
    }
    """
    try:
        body, _ = gh("/graphql", payload={"query": query, "variables": {"login": USER}})
        collection = (((body.get("data") or {}).get("user") or {})
                      .get("contributionsCollection") or {})
        calendar = collection.get("contributionCalendar") or {}
        days = [
            {"date": day.get("date"), "count": int(day.get("contributionCount") or 0)}
            for week in (calendar.get("weeks") or [])
            for day in (week.get("contributionDays") or [])
            if day.get("date")
        ]
        days.sort(key=lambda d: d["date"])
        result["days"] = days
        result["total"] = int(calendar.get("totalContributions")
                              or collection.get("totalCommitContributions") or 0)
        result["current"], result["best"] = streak_from_days(days)
    except Exception as exc:  # noqa: BLE001
        log(f"contributions fallback: {exc}")
    return result


def repo_card_data(repos: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_name = {str(r.get("name", "")).lower(): r for r in repos}
    cards: list[dict[str, Any]] = []
    for name in MAIN_REPOS:
        repo = by_name.get(name.lower())
        if not repo:
            try:
                repo, _ = gh(f"/repos/{USER}/{name}")
            except Exception:  # noqa: BLE001
                repo = {}
        cards.append({
            "name": name,
            "description": repo.get("description") or "No description yet.",
            "language": repo.get("language") or "—",
            "stars": int(repo.get("stargazers_count") or 0),
            "url": repo.get("html_url") or f"https://github.com/{USER}/{name}",
        })
    return cards


# ---------------------------------------------------------------------------
# SVG helpers
# ---------------------------------------------------------------------------

def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def txt(x_pos: float, y_pos: float, value: Any, size: float = 10,
        fill: str = "#c9d1e8", anchor: str = "start", weight: int = 400,
        extra: str = "") -> str:
    return (
        f'<text x="{x_pos:g}" y="{y_pos:g}" font-family="{MONO}" '
        f'font-size="{size:g}" fill="{fill}" text-anchor="{anchor}" '
        f'font-weight="{weight}" {extra}>{esc(value)}</text>'
    )


def rect(x_pos: float, y_pos: float, w: float, h: float, fill: str,
         extra: str = "") -> str:
    return f'<rect x="{x_pos:g}" y="{y_pos:g}" width="{w:g}" height="{h:g}" fill="{fill}" {extra}/>'


def stars(count: int) -> str:
    return "★" * min(count, 5) if count else "☆"


def render_studio(w: dict[str, Any], commits: list[dict[str, str]],
                  langs: list[str], user: dict[str, Any]) -> str:
    code = int(w.get("weather_code") or 3)
    label, kind = WMO.get(code, ("UNKNOWN", "cloudy"))
    is_day = int(w.get("is_day") or 0) == 1
    temp = float(w.get("temperature_2m") or 0)
    temp_txt = f"{temp:+.0f}" if abs(temp) >= 0.5 else "0"
    cloud = int(round(float(w.get("cloud_cover") or 0)))
    precip = float(w.get("precipitation") or 0)
    wind = float(w.get("wind_speed_10m") or 0)
    humidity = int(round(float(w.get("relative_humidity_2m") or 0)))
    clock = str(w.get("time") or "")[11:16] or datetime.now(MOSCOW).strftime("%H:%M")

    sky_top = "#111b3d" if not is_day else "#1d4f73"
    sky_bottom = "#1c2952" if not is_day else "#67a4bd"
    p: list[str] = []
    p.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="360" '
        f'viewBox="0 0 900 360" role="img" aria-labelledby="studioTitle studioDesc" '
        f'shape-rendering="crispEdges">'
    )
    p.append(
        '<title id="studioTitle">Slasher night studio - live weather and commit log</title>'
        '<desc id="studioDesc">Pixel-art developer room for Dirfiks3. The window shows live '
        'weather for Zelenodolsk from Open-Meteo. The monitor shows the latest GitHub commits. '
        'The shelf shows Rust, TypeScript, C, Assembly and Python.</desc>'
    )
    p.append("<defs>")
    p.append(
        '<linearGradient id="wall" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#080a12"/><stop offset="1" stop-color="#0d1120"/>'
        '</linearGradient>'
        '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{sky_top}"/><stop offset="1" stop-color="{sky_bottom}"/>'
        '</linearGradient>'
        '<linearGradient id="screen" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#07101c"/><stop offset="1" stop-color="#03060b"/>'
        '</linearGradient>'
        '<linearGradient id="desk" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#333a55"/><stop offset="1" stop-color="#1d2234"/>'
        '</linearGradient>'
        '<linearGradient id="floor" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#101322"/><stop offset="1" stop-color="#070911"/>'
        '</linearGradient>'
        '<pattern id="wallGrid" width="24" height="24" patternUnits="userSpaceOnUse">'
        '<path d="M24 0H0V24" fill="none" stroke="#1a2036" stroke-width="1" opacity="0.35"/>'
        '</pattern>'
        '<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">'
        '<rect width="4" height="1" fill="#9fd8ff" opacity="0.035"/>'
        '</pattern>'
        '<filter id="neon" x="-40%" y="-40%" width="180%" height="180%">'
        '<feGaussianBlur stdDeviation="3.5" result="b"/>'
        '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>'
        '</filter>'
        '<filter id="soft" x="-30%" y="-30%" width="160%" height="160%">'
        '<feGaussianBlur stdDeviation="7"/>'
        '</filter>'
        '<clipPath id="windowClip"><rect x="34" y="42" width="214" height="122"/>'
        '</clipPath><clipPath id="screenClip"><rect x="300" y="144" width="312" height="110"/>'
        '</clipPath>'
    )
    p.append("</defs>")

    # Room shell
    p.append(rect(0, 0, 900, 360, "url(#wall)"))
    p.append(rect(0, 0, 900, 360, "url(#wallGrid)"))
    p.append(rect(0, 300, 900, 60, "url(#floor)"))
    for i in range(0, 900, 45):
        p.append(rect(i, 316, 22, 2, "#171c2d", 'opacity="0.55"'))
        p.append(rect(i + 18, 336, 28, 2, "#151a2a", 'opacity="0.5"'))
    p.append(rect(0, 298, 900, 3, "#232942"))

    # Echo / ambient light
    p.append('<ellipse cx="450" cy="235" rx="270" ry="95" fill="#3d55a8" opacity="0.11" filter="url(#soft)"/>')
    p.append('<ellipse cx="742" cy="76" rx="155" ry="48" fill="#ff4fc8" opacity="0.13" filter="url(#soft)"/>')

    # Window frame
    p.append(rect(24, 32, 234, 146, "#232a40"))
    p.append(rect(28, 36, 226, 138, "#0b0f1a"))
    p.append(rect(34, 42, 214, 122, "url(#sky)"))
    p.append('<g clip-path="url(#windowClip)">')
    if not is_day:
        star_map = [(48, 54), (66, 73), (90, 52), (112, 61), (138, 49), (158, 70),
                    (182, 55), (205, 65), (222, 51), (75, 91), (146, 84), (214, 93),
                    (54, 112), (120, 105), (190, 118)]
        for sx, sy in star_map:
            p.append(rect(sx, sy, 2, 2, "#cfe4ff", 'opacity="0.8"'))
        # blocky moon
        p.append(rect(190, 58, 26, 26, "#dfe8ff", 'opacity="0.9"'))
        p.append(rect(196, 52, 18, 38, "#dfe8ff", 'opacity="0.9"'))
        p.append(rect(184, 64, 38, 18, "#dfe8ff", 'opacity="0.9"'))
        p.append(rect(190, 78, 8, 6, "#c1cce8"))
        p.append(rect(204, 60, 6, 5, "#c1cce8"))
    else:
        p.append(rect(188, 56, 28, 28, "#ffd36e", 'opacity="0.95"'))
        p.append(rect(194, 50, 18, 40, "#ffd36e", 'opacity="0.95"'))
        p.append(rect(182, 62, 40, 18, "#ffd36e", 'opacity="0.95"'))
        p.append(rect(182, 70, 54, 2, "#ffe3a0", 'opacity="0.35"'))

    # clouds / precipitation
    cloudy = cloud > 35 or kind in {"cloudy", "rain", "snow", "storm", "fog"}
    if cloudy:
        p.append(rect(45, 86, 54, 9, "#8fa3c7", 'opacity="0.8"'))
        p.append(rect(58, 79, 38, 9, "#8fa3c7", 'opacity="0.8"'))
        p.append(rect(70, 72, 18, 9, "#8fa3c7", 'opacity="0.8"'))
        p.append(rect(126, 93, 65, 8, "#7f94b8", 'opacity="0.65"'))
        p.append(rect(141, 87, 36, 7, "#7f94b8", 'opacity="0.65"'))
    if kind == "rain" or precip > 0:
        for rx in (60, 78, 96, 136, 156, 176):
            p.append(rect(rx, 106, 2, 12, "#7ec8ff", 'opacity="0.7"'))
    if kind == "snow" or (temp < 0.5 and precip > 0):
        for sx, sy in [(52, 112), (72, 128), (92, 118), (116, 132), (142, 115),
                       (162, 129), (184, 118), (204, 134)]:
            p.append(rect(sx, sy, 3, 3, "#eef7ff", 'opacity="0.85"'))
    if kind == "storm":
        p.append('<path d="M132 108l-13 20h9l-7 17 20-24h-9l8-13z" fill="#ffd36e"/>')
    if kind == "fog":
        for fy, fx in [(100, 42), (112, 64), (124, 50)]:
            p.append(rect(fx, fy, 120, 3, "#c4d2e8", 'opacity="0.45"'))

    # city silhouette
    p.append(rect(34, 140, 214, 24, "#0a0d18", 'opacity="0.82"'))
    skyline = [(38, 128, 18, 16), (60, 118, 13, 26), (77, 134, 22, 10),
               (104, 124, 16, 20), (124, 116, 11, 28), (139, 132, 26, 12),
               (170, 121, 14, 23), (189, 130, 18, 14), (211, 113, 12, 31),
               (227, 136, 17, 8)]
    for bx, by, bw, bh in skyline:
        p.append(rect(bx, by, bw, bh, "#090c16"))
        if bw >= 14:
            p.append(rect(bx + 4, by + 6, 3, 3, "#f5c86b", 'opacity="0.55"'))
            p.append(rect(bx + 10, by + 13, 3, 3, "#72d4ff", 'opacity="0.45"'))
    p.append("</g>")
    p.append(rect(139, 42, 4, 122, "#1b2238"))
    p.append(rect(34, 99, 214, 4, "#1b2238"))
    p.append(rect(34, 42, 214, 2, "#3a4463"))

    # weather panel
    p.append(rect(24, 190, 234, 70, "#0a0e19", 'stroke="#232b45"'))
    p.append(rect(24, 190, 4, 70, "#65d6a0"))
    p.append(txt(38, 205, f"{CITY} / LIVE", 8.5, "#7d8aa8", weight=700, extra='letter-spacing="1.4"'))
    p.append(txt(38, 236, f"{temp_txt}°C", 25, "#eef5ff", weight=700))
    p.append(txt(118, 218, label, 9, "#9fb5d8", weight=700))
    p.append(txt(118, 232, f"CLOUD {cloud}%  ·  {clock} MSK", 7.6, "#6e7f9d"))
    p.append(txt(118, 244, f"PRECIP {precip:.1f}mm  ·  WIND {wind:.0f}km/h", 7.2, "#6e7f9d"))
    p.append(txt(38, 252, f"HUMIDITY {humidity}%  ·  OPEN-METEO", 6.8, "#4e5d78", extra='letter-spacing="0.4"'))

    # Neon sign
    p.append('<g opacity="0.95">')
    p.append('<animate attributeName="opacity" values="0.78;1;0.86;1" dur="5s" repeatCount="indefinite"/>')
    p.append(rect(616, 30, 256, 78, "#0b0b16", 'stroke="#402646"'))
    p.append(rect(621, 35, 246, 68, "none", 'stroke="#ff4fc8" opacity="0.45"'))
    p.append(rect(647, 42, 194, 2, "#ff4fc8", 'opacity="0.55"'))
    p.append(txt(744, 74, "SLASHER", 33, "#ff79d8", anchor="middle", weight=700,
                 extra='letter-spacing="4" filter="url(#neon)"'))
    p.append(rect(679, 84, 130, 17, "#14111e", 'stroke="#65d6a0"'))
    p.append(txt(744, 96, "#FCKCS", 10, "#8ff0c3", anchor="middle", weight=700,
                 extra='letter-spacing="3"'))
    p.append("</g>")
    p.append(rect(610, 116, 9, 9, "#2a1731"))
    p.append(rect(870, 110, 6, 12, "#2a1731"))

    # Shelf and books
    p.append(rect(620, 146, 250, 8, "#2a3047"))
    p.append(rect(620, 154, 250, 3, "#111521"))
    p.append(rect(628, 157, 234, 4, "#0b0e18", 'opacity="0.8"'))
    p.append(rect(626, 210, 238, 8, "#2a3047"))
    p.append(rect(626, 218, 238, 3, "#111521"))
    shelf_colors = [LANG_STYLE.get(lang, ("#7f8ea3", lang[:5].upper())) for lang in langs]
    bx = 640
    heights = [49, 43, 54, 40, 47, 45]
    for idx, (color, short) in enumerate(shelf_colors):
        bh = heights[idx % len(heights)]
        by = 210 - bh
        bw = 20
        p.append(rect(bx, by, bw, bh, color))
        p.append(rect(bx, by, 3, bh, "#ffffff", 'opacity="0.18"'))
        p.append(rect(bx, by + bh - 5, bw, 5, "#000000", 'opacity="0.22"'))
        p.append(txt(bx + bw / 2 + 2, by + bh - 9, short, 7.4, "#111521", anchor="middle",
                     weight=700, extra=f'transform="rotate(-90 {bx + bw / 2 + 2:g} {by + bh - 9:g})"'))
        bx += 30
    # little plant on shelf
    p.append(rect(824, 184, 18, 20, "#273149"))
    p.append(rect(821, 177, 24, 8, "#273149"))
    p.append('<path d="M833 177c-8-10-2-18 4-22 3 9 2 17-4 22zm0 0c10-8 7-18 1-24-5 8-5 17-1 24z" fill="#4c8f73"/>')

    # Desk
    p.append(rect(244, 268, 440, 12, "url(#desk)"))
    p.append(rect(244, 268, 440, 2, "#4a5374"))
    p.append(rect(252, 278, 10, 58, "#22283d"))
    p.append(rect(666, 278, 10, 58, "#22283d"))
    p.append(rect(246, 334, 22, 5, "#181c2c"))
    p.append(rect(660, 334, 22, 5, "#181c2c"))
    p.append(rect(300, 280, 110, 3, "#111522", 'opacity="0.7"'))
    # mug
    p.append(rect(612, 246, 18, 22, "#2c3350"))
    p.append(rect(615, 248, 12, 3, "#5b678c"))
    p.append('<path d="M630 251h6v9h-6" fill="none" stroke="#5b678c" stroke-width="2"/>')
    p.append(rect(617, 241, 2, 5, "#7d8aa8", 'opacity="0.45"'))
    p.append(rect(622, 238, 2, 8, "#7d8aa8", 'opacity="0.35"'))

    # Monitor: bezel, screen and stand share exact edges so nothing floats.
    p.append(rect(286, 112, 340, 156, "#151a29", 'stroke="#343d5c"'))
    p.append(rect(294, 120, 324, 140, "#0a0e19", 'stroke="#232a40"'))
    p.append(rect(300, 126, 312, 128, "url(#screen)"))
    p.append(rect(300, 126, 312, 18, "#0c1424"))
    p.append(rect(300, 144, 312, 1, "#26324e"))
    p.append(rect(306, 132, 5, 5, "#ff6b81"))
    p.append(rect(315, 132, 5, 5, "#ffd36e"))
    p.append(rect(324, 132, 5, 5, "#65d6a0"))
    p.append(txt(337, 138, f"commits.log — @{USER}", 7.2, "#7888a8"))
    p.append(rect(506, 132, 96, 6, "#151e31"))
    p.append(rect(508, 133, 24, 4, "#3b4d73"))
    p.append('<g clip-path="url(#screenClip)">')
    p.append(rect(300, 145, 312, 109, "url(#scan)"))
    if commits:
        for i, commit in enumerate(commits[:8]):
            ly = 161 + i * 11
            sha = (commit.get("sha") or "")[:5]
            msg = trunc(commit.get("msg") or "no message", 52)
            color = "#9fd8ff" if i != 7 else "#8ff0c3"
            p.append(txt(307, ly, f"{sha:>5}", 7.3, "#52627f"))
            p.append(txt(345, ly, msg, 7.5, color))
    else:
        p.append(txt(307, 168, "offline: no commits fetched", 8, "#ff8aa5"))
        p.append(txt(307, 182, "run the workflow with GITHUB_TOKEN", 7.4, "#6e7f9d"))
    p.append(txt(307, 248, "› _", 8, "#8ff0c3"))
    p.append("</g>")
    p.append(rect(440, 268, 44, 8, "#252b42"))
    p.append(rect(420, 276, 84, 6, "#20263b"))
    p.append(rect(294, 120, 3, 140, "#ffffff", 'opacity="0.04"'))

    # Gaming chair + sleeping cat
    p.append(rect(748, 208, 94, 94, "#1c1c2f", 'stroke="#353552"'))
    p.append(rect(756, 216, 78, 64, "#24243d"))
    p.append(rect(794, 220, 2, 56, "#353552"))
    p.append(rect(762, 226, 20, 4, "#8c7cff", 'opacity="0.65"'))
    p.append(rect(762, 236, 14, 3, "#ff4fc8", 'opacity="0.45"'))
    p.append(rect(732, 298, 126, 17, "#26263e", 'stroke="#3c3c5c"'))
    p.append(rect(742, 315, 10, 28, "#1d1d30"))
    p.append(rect(836, 315, 10, 28, "#1d1d30"))
    p.append(rect(732, 341, 126, 5, "#151522"))
    # cat curled on the seat
    p.append(rect(770, 279, 56, 15, "#d98b4a"))
    p.append(rect(776, 273, 34, 8, "#d98b4a"))
    p.append(rect(778, 267, 9, 8, "#d98b4a"))
    p.append(rect(798, 269, 7, 7, "#d98b4a"))
    p.append(rect(779, 267, 4, 4, "#f0ad6d"))
    p.append(rect(800, 270, 3, 3, "#f0ad6d"))
    p.append(rect(788, 281, 7, 2, "#2a1c16"))
    p.append(rect(771, 288, 10, 4, "#c2783f"))
    p.append('<path d="M824 285c12 0 14 8 8 10-7 2-8-4-14-2" fill="none" stroke="#c2783f" stroke-width="4" stroke-linecap="square"/>')
    p.append(txt(827, 268, "z", 8, "#8c7cff", weight=700))
    p.append(txt(836, 260, "z", 7, "#8c7cff", weight=700))
    p.append(txt(843, 253, "Z", 6, "#8c7cff", weight=700))

    # Small pixel cat/plant details on floor
    p.append(rect(540, 332, 30, 3, "#1a1f31"))
    p.append(rect(720, 330, 12, 3, "#1a1f31"))
    p.append(txt(24, 350, "ROOM.01 / local-first / no telemetry", 7.5, "#3f4b66",
                 extra='letter-spacing="1.2"'))
    p.append(txt(876, 350, f"sync {datetime.now(MOSCOW).strftime('%Y-%m-%d %H:%M')} MSK",
                 7.2, "#3f4b66", anchor="end"))
    p.append("</svg>")
    return "".join(p)


def render_stats(user: dict[str, Any], repos: list[dict[str, Any]],
                 cards: list[dict[str, Any]], commits: int,
                 contrib: dict[str, Any]) -> str:
    public_repos = int(user.get("public_repos") or len(repos))
    total_stars = sum(int(r.get("stargazers_count") or 0) for r in repos)
    current = int(contrib.get("current") or 0)
    best = int(contrib.get("best") or 0)
    year_total = int(contrib.get("total") or 0)
    now = datetime.now(MOSCOW).strftime("%Y-%m-%d %H:%M")

    p: list[str] = []
    p.append(
        '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="360" '
        'viewBox="0 0 900 360" role="img" aria-labelledby="statsTitle statsDesc" '
        'shape-rendering="crispEdges">'
    )
    p.append(
        '<title id="statsTitle">Dirfiks3 GitHub stats</title>'
        '<desc id="statsDesc">Live counters for commits, stars, public repositories and '
        'contribution streaks, plus the four main repositories with language and stars.</desc>'
    )
    p.append("<defs>")
    p.append(
        '<linearGradient id="sbg" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#070910"/><stop offset="0.55" stop-color="#0a0d17"/>'
        '<stop offset="1" stop-color="#0e1220"/></linearGradient>'
        '<linearGradient id="card" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#0d1120"/><stop offset="1" stop-color="#080b14"/>'
        '</linearGradient>'
        '<pattern id="sgrid" width="30" height="30" patternUnits="userSpaceOnUse">'
        '<path d="M30 0H0V30" fill="none" stroke="#1b2238" stroke-width="1" opacity="0.45"/>'
        '</pattern>'
        '<filter id="sglow" x="-40%" y="-40%" width="180%" height="180%">'
        '<feGaussianBlur stdDeviation="4" result="b"/>'
        '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    )
    p.append("</defs>")
    p.append(rect(0, 0, 900, 360, "url(#sbg)"))
    p.append(rect(0, 0, 900, 360, "url(#sgrid)"))

    # header
    p.append('<g><rect x="24" y="24" width="6" height="12" fill="#65d6a0"/>'
             '<animate attributeName="opacity" values="1;0.25;1" dur="2.4s" '
             'repeatCount="indefinite"/></g>')
    p.append(txt(40, 35, "GITHUB / TELEMETRY", 11, "#dbe4ff", weight=700,
                 extra='letter-spacing="2.2"'))
    p.append(txt(876, 34, f"LIVE · SYNC {now} MSK", 8, "#6e7f9d", anchor="end",
                 extra='letter-spacing="0.8"'))
    p.append(rect(24, 46, 852, 1, "#26304a"))
    p.append(txt(24, 60, f"@{USER}  ·  1Y CONTRIBUTIONS {year_total}", 7.4, "#56647f",
                 extra='letter-spacing="0.8"'))

    counters = [
        ("TOTAL COMMITS", f"{commits:,}", "across owned repos", "#8c7cff"),
        ("STARS", f"{total_stars:,}", "public repositories", "#ffd36e"),
        ("PUBLIC REPOS", f"{public_repos:,}", "github.com/" + USER, "#65d6a0"),
        ("STREAK", f"{current}d", f"best {best}d", "#ff79d8"),
    ]
    for i, (label, value, sub, color) in enumerate(counters):
        cx = 24 + i * 216
        p.append(rect(cx, 70, 204, 74, "url(#card)", 'stroke="#222a40"'))
        p.append(rect(cx, 70, 204, 3, color, 'opacity="0.9"'))
        p.append(rect(cx + 12, 86, 6, 6, color))
        p.append(txt(cx + 24, 93, label, 7.2, "#7b8aa8", weight=700, extra='letter-spacing="1"'))
        p.append(txt(cx + 12, 126, value, 27, "#edf3ff", weight=700))
        p.append(txt(cx + 12, 138, sub, 7.2, "#56647f"))

    # repository cards
    for i, card in enumerate(cards):
        col, row = i % 2, i // 2
        cx = 24 + col * 438
        cy = 160 + row * 97
        p.append(rect(cx, cy, 414, 87, "url(#card)", 'stroke="#222a40"'))
        p.append(rect(cx, cy, 3, 87, "#8c7cff", 'opacity="0.8"'))
        p.append(txt(cx + 14, cy + 18, card["name"], 12, "#e7eeff", weight=700))
        p.append(txt(cx + 400, cy + 17, f"0{i + 1}", 8, "#3f4b66", anchor="end", weight=700))
        desc_lines = textwrap.wrap(str(card["description"] or "").strip(), width=64)[:2]
        if not desc_lines:
            desc_lines = ["No description yet."]
        if len(textwrap.wrap(str(card["description"] or "").strip(), width=64)) > 2:
            desc_lines[-1] = trunc(desc_lines[-1] + " …", 64)
        p.append(txt(cx + 14, cy + 36, desc_lines[0], 7.6, "#8e9ab4"))
        if len(desc_lines) > 1:
            p.append(txt(cx + 14, cy + 47, desc_lines[1], 7.6, "#8e9ab4"))
        lang = card["language"]
        color = LANG_STYLE.get(lang, ("#7f8ea3", ""))[0]
        p.append(rect(cx + 14, cy + 62, 7, 7, color))
        p.append(txt(cx + 27, cy + 69, lang, 8, "#b9c5dc", weight=700))
        p.append(txt(cx + 400, cy + 69, f"{stars(card['stars'])}  {card['stars']}", 8,
                     "#ffd36e", anchor="end", weight=700))
        p.append(txt(cx + 14, cy + 81, f"github.com/{USER}/{card['name']}", 6.8, "#43506b"))

    p.append(rect(24, 344, 852, 1, "#1d2539"))
    p.append(txt(24, 354, "RUST · C · ASM · TYPESCRIPT  /  LOCAL-FIRST  /  0 TELEMETRY",
                 7, "#43506b", extra='letter-spacing="0.8"'))
    p.append(txt(876, 354, "AUTO-GENERATED", 7, "#43506b", anchor="end",
                 extra='letter-spacing="1"'))
    p.append("</svg>")
    return "".join(p)


def fmt_bytes(value: int) -> str:
    size = float(value)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.1f} {unit}" if unit != "B" else f"{int(size)} B"
        size /= 1024
    return f"{size:.1f} GB"


def relative_time(iso: str) -> str:
    try:
        stamp = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        delta = datetime.now(timezone.utc) - stamp.astimezone(timezone.utc)
        seconds = max(0, int(delta.total_seconds()))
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


def render_languages(rows: list[dict[str, Any]], repo_count: int) -> str:
    total_bytes = sum(int(row["bytes"]) for row in rows)
    max_pct = max((float(row["percent"]) for row in rows), default=1.0) or 1.0
    now = datetime.now(MOSCOW).strftime("%Y-%m-%d %H:%M")
    p: list[str] = []
    p.append(
        '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="340" '
        'viewBox="0 0 900 340" role="img" aria-labelledby="langTitle langDesc" '
        'shape-rendering="crispEdges">'
    )
    p.append(
        '<title id="langTitle">Dirfiks3 language distribution</title>'
        '<desc id="langDesc">Percentage of code by language across all public repositories.</desc>'
    )
    p.append("<defs>")
    p.append(
        '<linearGradient id="lgbg" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#070910"/><stop offset="0.55" stop-color="#0a0d17"/>'
        '<stop offset="1" stop-color="#0e1220"/></linearGradient>'
        '<pattern id="lggrid" width="30" height="30" patternUnits="userSpaceOnUse">'
        '<path d="M30 0H0V30" fill="none" stroke="#1b2238" stroke-width="1" opacity="0.45"/>'
        '</pattern>'
    )
    p.append("</defs>")
    p.append(rect(0, 0, 900, 340, "url(#lgbg)"))
    p.append(rect(0, 0, 900, 340, "url(#lggrid)"))

    p.append(rect(24, 24, 6, 12, "#8c7cff"))
    p.append(txt(40, 35, "LANGUAGE MAP / ALL PUBLIC REPOS", 11, "#dbe4ff", weight=700,
                 extra='letter-spacing="2.2"'))
    p.append(txt(876, 34, f"LIVE · SYNC {now} MSK", 8, "#6e7f9d", anchor="end",
                 extra='letter-spacing="0.8"'))
    p.append(rect(24, 46, 852, 1, "#26304a"))
    p.append(txt(24, 60, f"@{USER}  ·  {repo_count} REPOS  ·  {fmt_bytes(total_bytes)} OF CODE",
                 7.4, "#56647f", extra='letter-spacing="0.8"'))

    # stacked distribution bar
    bar_x, bar_y, bar_w, bar_h = 24, 72, 852, 20
    cursor = float(bar_x)
    for row in rows:
        width = float(row["percent"]) / 100.0 * bar_w
        if width <= 0:
            continue
        p.append(rect(cursor, bar_y, width, bar_h, str(row["color"])))
        cursor += width
    p.append(rect(bar_x, bar_y, bar_w, 1, "#ffffff", 'opacity="0.08"'))

    for i, row in enumerate(rows[:14]):
        col = 0 if i < 7 else 1
        line = i if col == 0 else i - 7
        x0 = 24 if col == 0 else 462
        y0 = 132 + line * 24
        pct = float(row["percent"])
        bar_len = max(1.0, pct / max_pct * 150.0) if pct > 0 else 0.0
        p.append(rect(x0, y0 - 8, 9, 9, str(row["color"])))
        p.append(txt(x0 + 16, y0, trunc(row["name"], 18), 8.6, "#c9d4e8", weight=700))
        p.append(rect(x0 + 150, y0 - 6, 150, 4, "#151b2b"))
        if bar_len:
            p.append(rect(x0 + 150, y0 - 6, bar_len, 4, str(row["color"])))
        p.append(txt(x0 + 320, y0, f"{pct:.2f}%", 8.6, "#e7eeff", anchor="end", weight=700))
        p.append(txt(x0 + 405, y0, fmt_bytes(int(row["bytes"])), 7.0, "#56647f", anchor="end"))

    p.append(rect(24, 314, 852, 1, "#1d2539"))
    p.append(txt(24, 327, "BYTES FROM GITHUB LANGUAGES API  /  NO THIRD-PARTY STATS",
                 7, "#43506b", extra='letter-spacing="0.8"'))
    p.append(txt(876, 327, "AUTO-GENERATED", 7, "#43506b", anchor="end",
                 extra='letter-spacing="1"'))
    p.append("</svg>")
    return "".join(p)


def render_commits(commits: list[dict[str, str]]) -> str:
    now = datetime.now(MOSCOW).strftime("%Y-%m-%d %H:%M")
    rows = commits[:8]
    p: list[str] = []
    p.append(
        '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="340" '
        'viewBox="0 0 900 340" role="img" aria-labelledby="commitTitle commitDesc" '
        'shape-rendering="crispEdges">'
    )
    p.append(
        '<title id="commitTitle">Dirfiks3 commit branch</title>'
        '<desc id="commitDesc">Live branch with the latest commits from the Dirfiks3 repositories.</desc>'
    )
    p.append("<defs>")
    p.append(
        '<linearGradient id="cgbg" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#070910"/><stop offset="0.55" stop-color="#0a0d17"/>'
        '<stop offset="1" stop-color="#0e1220"/></linearGradient>'
        '<pattern id="cggrid" width="30" height="30" patternUnits="userSpaceOnUse">'
        '<path d="M30 0H0V30" fill="none" stroke="#1b2238" stroke-width="1" opacity="0.45"/>'
        '</pattern>'
        '<filter id="cglow" x="-40%" y="-40%" width="180%" height="180%">'
        '<feGaussianBlur stdDeviation="3" result="b"/>'
        '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    )
    p.append("</defs>")
    p.append(rect(0, 0, 900, 340, "url(#cgbg)"))
    p.append(rect(0, 0, 900, 340, "url(#cggrid)"))

    p.append(rect(24, 24, 6, 12, "#65d6a0"))
    p.append(txt(40, 35, "COMMIT BRANCH / LIVE", 11, "#dbe4ff", weight=700,
                 extra='letter-spacing="2.2"'))
    p.append(txt(876, 34, f"SYNC {now} MSK", 8, "#6e7f9d", anchor="end",
                 extra='letter-spacing="0.8"'))
    p.append(rect(24, 46, 852, 1, "#26304a"))
    p.append(txt(24, 60, f"main  ·  last {len(rows)} commits  ·  @{USER}",
                 7.4, "#56647f", extra='letter-spacing="0.8"'))

    if rows:
        top_y = 88
        step = 28
        last_y = top_y + (len(rows) - 1) * step
        p.append(f'<path d="M72 {top_y - 8}V{last_y + 12}" fill="none" '
                 'stroke="#394564" stroke-width="2"/>')
        # decorative side lane that rejoins the main branch
        for branch_index in (2, 5):
            if branch_index < len(rows):
                by = top_y + branch_index * step
                p.append(f'<path d="M72 {by}C92 {by - 12} 108 {by + 12} 126 {by}'
                         f'C108 {by + 16} 88 {by + 22} 72 {by + step}" fill="none" '
                         'stroke="#8c7cff" stroke-width="2" opacity="0.55"/>')
                p.append(rect(122, by - 4, 8, 8, "#8c7cff", 'opacity="0.8"'))
        for i, commit in enumerate(rows):
            cy = top_y + i * step
            accent = ("#8c7cff", "#65d6a0", "#ff79d8")[i % 3]
            p.append(rect(67, cy - 5, 10, 10, accent, 'stroke="#070910"'))
            p.append(rect(69, cy - 3, 6, 6, "#0b0f1a", f'opacity="0.55"'))
            repo = trunc(commit.get("repo") or "repo", 18)
            sha = (commit.get("sha") or "")[:7]
            msg = trunc(commit.get("msg") or "no message", 76)
            when = relative_time(commit.get("date") or "")
            p.append(txt(150, cy - 6, f"{repo}  ·  {sha}", 7.2, "#667792"))
            p.append(txt(150, cy + 8, msg, 8.6, "#c9d4e8"))
            p.append(txt(876, cy - 6, when, 7.2, "#667792", anchor="end"))
            if i < len(rows) - 1:
                p.append(rect(150, cy + 15, 726, 1, "#151c2d", 'opacity="0.8"'))
    else:
        p.append(txt(72, 150, "offline: no commits fetched", 10, "#ff8aa5", weight=700))
        p.append(txt(72, 168, "run the workflow with GITHUB_TOKEN", 8, "#6e7f9d"))

    p.append(rect(24, 314, 852, 1, "#1d2539"))
    p.append(txt(24, 327, "MAIN BRANCH  /  GITHUB REST API  /  UPDATED EVERY 6 HOURS",
                 7, "#43506b", extra='letter-spacing="0.8"'))
    p.append(txt(876, 327, "AUTO-GENERATED", 7, "#43506b", anchor="end",
                 extra='letter-spacing="1"'))
    p.append("</svg>")
    return "".join(p)


def main() -> int:
    ASSETS.mkdir(parents=True, exist_ok=True)
    log(f"token: {'present' if TOKEN else 'absent (public API fallback)'}")

    w = weather()
    user = user_info()
    repos = repositories()
    langs, language_rows = language_stats(repos)
    all_commits = recent_commits(repos)
    commits_log = all_commits[:8]
    commit_total = total_commits(repos)
    contrib = contributions()
    if not contrib.get("days"):
        contrib = commit_date_fallback(all_commits)
    if not commit_total and contrib.get("total"):
        commit_total = int(contrib["total"])
    cards = repo_card_data(repos)

    log(f"weather: {w.get('temperature_2m')}C, code {w.get('weather_code')}")
    log(f"repos: {len(repos)}, commits: {commit_total}, streak: "
        f"{contrib.get('current')}/{contrib.get('best')}")
    log(f"log lines: {len(commits_log)}; languages: {', '.join(langs)}")
    log("language share: " + ", ".join(
        f"{row['name']} {row['percent']:.1f}%" for row in language_rows[:6]))

    studio = render_studio(w, commits_log, langs, user)
    stats = render_stats(user, repos, cards, commit_total, contrib)
    languages = render_languages(language_rows, len(repos))
    commits_svg = render_commits(all_commits[:8])

    (ASSETS / "studio.svg").write_text(studio, encoding="utf-8")
    (ASSETS / "stats.svg").write_text(stats, encoding="utf-8")
    (ASSETS / "languages.svg").write_text(languages, encoding="utf-8")
    (ASSETS / "commits.svg").write_text(commits_svg, encoding="utf-8")
    log("wrote assets/studio.svg, assets/stats.svg, assets/languages.svg, assets/commits.svg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
