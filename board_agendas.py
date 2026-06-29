#!/usr/bin/env python3
"""
board_agendas.py -- scrape recent meeting agendas from the CA Water Boards.

The State Water Board and the 9 Regional Water Quality Control Boards each
publish agendas at a DIFFERENT, inconsistent URL (verified live 2026-06 by
crawling each board's /board_info/ landing page -- the tidy
/board_info/agendas/ pattern only holds for a few regions). This module hard-
codes the verified agenda URLs and extracts the most recent agenda PDFs from
each, handling the two-level "year page" layout (R3, R8) by following one hop.

Returns a list of {board, group, title, link, datekey} for the digest's
"Board Agendas" section. Import build_digest's section, or run standalone.
"""

import re
import sys
import time
import requests
from datetime import datetime
from urllib.parse import urljoin
from bs4 import BeautifulSoup

HDR = {"User-Agent": ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36")}

# Verified agenda URLs (label, agenda_url). State board uses its calendar page.
BOARDS = [
    ("State Water Board",          "https://www.waterboards.ca.gov/board_info/calendar/"),
    ("R1 North Coast",             "https://www.waterboards.ca.gov/northcoast/board_info/board_meetings/"),
    ("R2 San Francisco Bay",       "https://www.waterboards.ca.gov/sanfranciscobay/board_info/agenda.html"),
    ("R3 Central Coast",           "https://www.waterboards.ca.gov/centralcoast/board_info/agendas/"),
    ("R4 Los Angeles",             "https://www.waterboards.ca.gov/losangeles/board_info/agenda/"),
    ("R5 Central Valley",          "https://www.waterboards.ca.gov/centralvalley/board_info/meetings/"),
    ("R6 Lahontan",                "https://www.waterboards.ca.gov/lahontan/board_info/agenda/"),  # JS-redirect stub -> _get follows it
    ("R7 Colorado River Basin",    "https://www.waterboards.ca.gov/coloradoriver/board_info/agenda/"),
    ("R8 Santa Ana",               "https://www.waterboards.ca.gov/santaana/board_info/agendas/"),
    ("R9 San Diego",               "https://www.waterboards.ca.gov/sandiego/board_info/agendas/"),
]

_MONTHS = {m: i for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july",
     "august", "september", "october", "november", "december"], 1)}


def _recent_years() -> tuple:
    y = datetime.now().year
    return (str(y), str(y - 1))


def _date_key(s: str) -> tuple:
    """Best-effort (year, month, day) sort key from a filename or label."""
    s = s.lower()
    m = re.search(r"(\d{1,2})[-_/](\d{1,2})[-_/](20\d\d)", s)        # MM-DD-YYYY
    if m:
        mo, da, yr = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return (yr, mo, da)
    m = re.search(r"(20\d\d)[-_/]?(\d{2})[-_/]?(\d{2})", s)          # YYYYMMDD
    if m:
        return (int(m.group(1)), int(m.group(2)), int(m.group(3)))
    for name, mo in _MONTHS.items():                                 # Month YYYY
        if name in s:
            y = re.search(r"20\d\d", s)
            if y:
                return (int(y.group()), mo, 0)
    y = re.search(r"20\d\d", s)                                      # year only
    return (int(y.group()), 0, 0) if y else (0, 0, 0)


def _get(url: str):
    """GET a page, transparently following a `window.location = "..."` JS
    redirect (some board pages, e.g. R6 Lahontan, are redirect stubs)."""
    r = requests.get(url, headers=HDR, timeout=15)
    m = re.search(r'window\.location\s*=\s*["\']([^"\']+)["\']', r.text)
    if m and len(r.text) < 2000:
        return requests.get(urljoin(url, m.group(1)), headers=HDR, timeout=15)
    return r


def _agenda_pdfs(soup, base: str) -> list:
    """Collect (label, url, datekey) for agenda PDF links on a page."""
    years = _recent_years()
    out = []
    for a in soup.find_all("a", href=True):
        # Resolve to the absolute URL FIRST -- on two-level "year pages" (R3) the
        # link is relative (feb/agenda-feb-eng.pdf) and the year lives in the page
        # path, so filtering on the raw href would wrongly reject it.
        full = urljoin(base, a["href"])
        fl = full.lower()
        if not fl.endswith(".pdf"):
            continue
        label = a.get_text(strip=True) or full.rsplit("/", 1)[-1]
        fname = fl.rsplit("/", 1)[-1]
        name_text = f"{label} {fname}".lower()
        # Must be in an agenda context. Some boards (R2) name the PDF by date
        # only, so accept "agenda" anywhere in the URL -- but then exclude the
        # non-agenda docs (minutes, notices, schedules, procedures) that share
        # the same directory.
        if "agenda" not in fl and "agenda" not in name_text:
            continue
        if any(x in name_text for x in ("minutes", "procedure", "conduct",
                                        "roster", "schedule", "notice", "exhibit")):
            continue
        if not any(y in fl for y in years):   # year may live in the page path
            continue
        # skip Spanish-language duplicates -- check the URL, not the link text
        # (some boards, e.g. R1, mislabel the English PDF's link as "Spanish")
        if any(x in fl for x in ("espanol", "español", "spanish", "temario",
                                 "aviso", "-es.", "_es.", "-sp.", "_sp.",
                                 "-esp", "_esp", "_span", "-span")):
            continue
        out.append((label, full, _date_key(fl)))
    return out


def recent_agendas(url: str, limit: int = 2) -> list:
    """Return up to `limit` most-recent agenda PDFs for one board page,
    following a single 'year page' hop when the top page has too few."""
    try:
        soup = BeautifulSoup(_get(url).text, "html.parser")
    except Exception as e:
        print(f"    ! {url} failed: {e}", file=sys.stderr)
        return []

    docs = _agenda_pdfs(soup, url)

    if len(docs) < limit:  # two-level layout: follow the most recent year page
        years = _recent_years()
        yps = [urljoin(url, a["href"]) for a in soup.find_all("a", href=True)
               if re.search(r"20\d\d.*agendas?\.s?html", a["href"].lower())
               and any(y in a["href"] for y in years)]
        for yp in sorted(set(yps))[-1:]:
            try:
                docs += _agenda_pdfs(BeautifulSoup(_get(yp).text, "html.parser"), yp)
            except Exception:
                pass

    # dedupe by URL, sort newest first, cap
    seen, uniq = set(), []
    for d in sorted(docs, key=lambda x: x[2], reverse=True):
        if d[1] in seen:
            continue
        seen.add(d[1])
        uniq.append(d)
    return uniq[:limit]


def collect(limit_per_board: int = 2) -> list:
    """All boards -> flat list of agenda dicts for the digest."""
    items = []
    for label, url in BOARDS:
        ags = recent_agendas(url, limit_per_board)
        print(f"  + {label}: {len(ags)} recent agenda(s)", file=sys.stderr)
        if ags:
            for title, link, dk in ags:
                items.append({"board": label, "page": url, "title": title,
                              "link": link, "datekey": dk})
        else:
            # fallback: link to the (verified) agenda page so it's still surfaced
            items.append({"board": label, "page": url, "title": "Agenda page",
                          "link": url, "datekey": (0, 0, 0)})
        time.sleep(0.5)
    return items


if __name__ == "__main__":
    for it in collect():
        d = it["datekey"]
        print(f"{it['board']:24} {d[0]}-{d[1]:02d}-{d[2]:02d}  {it['title'][:40]:40} {it['link']}")
