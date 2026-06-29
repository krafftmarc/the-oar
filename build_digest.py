#!/usr/bin/env python3
"""
build_digest.py -- daily California Water Digest builder.

Pulls the RSS/Atom feeds listed in feeds.json, fetches + summarizes each NEW
story via fetch_story.py, saves it as Markdown under stories/, and assembles a
dated digest page under digests/ (plus digests/latest.md).

Deduplicates against state/seen_urls.json so every story is processed once.

Usage:
    python3 build_digest.py                 # full run
    python3 build_digest.py --no-summary    # skip the Claude summary (no API cost)
    python3 build_digest.py --max-new 5     # cap new stories this run
    python3 build_digest.py --dry-run       # list new items, fetch nothing
"""

import os
import re
import sys
import json
import time
import argparse
from datetime import datetime
from urllib.parse import urlparse
import xml.etree.ElementTree as ET

import requests
import fetch_story as fs   # reuse the fetch/extract/summarize helpers
import board_agendas       # CA Water Board agenda scraper (verified per-region URLs)

BASE       = os.path.dirname(os.path.abspath(__file__))
FEEDS_FILE = os.path.join(BASE, "feeds.json")
STATE_DIR  = os.path.join(BASE, "state")
SEEN_FILE  = os.path.join(STATE_DIR, "seen_urls.json")
DIGEST_DIR = os.path.join(BASE, "digests")


# -- config + state -----------------------------------------------------------

def load_feeds() -> dict:
    with open(FEEDS_FILE) as f:
        return json.load(f)


def load_seen() -> set:
    try:
        with open(SEEN_FILE) as f:
            return set(json.load(f))
    except (FileNotFoundError, ValueError):
        return set()


def save_seen(seen: set) -> None:
    os.makedirs(STATE_DIR, exist_ok=True)
    # keep the file bounded so it doesn't grow forever
    trimmed = list(seen)[-5000:]
    with open(SEEN_FILE, "w") as f:
        json.dump(trimmed, f, indent=0)


# -- feed parsing (feedparser if available, else stdlib) ----------------------

def _local(tag: str) -> str:
    return tag.split("}")[-1]


def _child_text(elem, localname: str) -> str:
    for c in elem:
        if _local(c.tag) == localname:
            return (c.text or "").strip()
    return ""


def _atom_link(elem) -> str:
    # Atom <link href="..."/>; prefer rel="alternate"
    fallback = ""
    for c in elem:
        if _local(c.tag) == "link":
            href = c.get("href")
            if href:
                if c.get("rel", "alternate") == "alternate":
                    return href
                fallback = fallback or href
    return fallback


def parse_feed_stdlib(content: bytes) -> list:
    items = []
    try:
        root = ET.fromstring(content)
    except ET.ParseError:
        return items
    for elem in root.iter():
        tag = _local(elem.tag)
        if tag == "item":          # RSS 2.0 (content:encoded carries the body)
            items.append({
                "title": _child_text(elem, "title"),
                "link":  _child_text(elem, "link"),
                "published": _child_text(elem, "pubDate"),
                "content_html": _child_text(elem, "encoded") or _child_text(elem, "description"),
            })
        elif tag == "entry":       # Atom
            items.append({
                "title": _child_text(elem, "title"),
                "link":  _atom_link(elem),
                "published": _child_text(elem, "published") or _child_text(elem, "updated"),
                "content_html": _child_text(elem, "content") or _child_text(elem, "summary"),
            })
    return items


def _entry_content(e) -> str:
    """Body HTML embedded in a feedparser entry (WordPress etc. include it)."""
    if e.get("content"):
        try:
            return e["content"][0].get("value", "")
        except (KeyError, IndexError, AttributeError):
            pass
    return e.get("summary", "") or e.get("description", "")


def parse_feed(url: str) -> list:
    resp = requests.get(url, headers=fs.HEADERS, timeout=20)
    resp.raise_for_status()
    try:
        import feedparser
        d = feedparser.parse(resp.content)
        return [{
            "title": e.get("title", ""),
            "link":  e.get("link", ""),
            "published": e.get("published", ""),
            "content_html": _entry_content(e),
        } for e in d.entries]
    except ImportError:
        return parse_feed_stdlib(resp.content)


# -- per-story processing -----------------------------------------------------

def html_to_text(html: str) -> str:
    """Strip an HTML fragment to plain text (for feed excerpts)."""
    if not html:
        return ""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "html.parser")
    for t in soup(["script", "style"]):
        t.decompose()
    return " ".join(soup.get_text(separator=" ").split())


def _looks_like_wall(title: str, body: str) -> bool:
    """Detect JS-redirect / consent interstitials masquerading as the article."""
    blob = f"{title} {body}".lower()
    return ("you are being redirected" in blob
            or (title and "redirect" in title.lower())
            or len((body or "").strip()) < 200)


def build_story(c: dict) -> tuple:
    """Best-effort full text. Returns (title, body, got_fulltext).

    Keeps the feed-provided title always, attempts a full-page fetch, and falls
    back to the feed excerpt when the page is unreachable or behind a bot wall.
    """
    link, feed_title = c["link"], c["title"]
    feed_text = html_to_text(c.get("content_html", ""))
    try:
        resp = fs.fetch_url(link)
        if fs.is_pdf(resp, link):
            t = feed_title or os.path.basename(urlparse(link).path)
            return t, fs.extract_pdf_text(resp.content), True
        if "waterboards.ca.gov" in link and any(
            kw in link for kw in ["agendas", "board_info", "board_meetings"]
        ):
            _t, body = fs.extract_gov_board_page(resp.text, link)
        else:
            _t, body = fs.extract_article_text(resp.text, link)
        if not _looks_like_wall(_t, body):
            return (feed_title or _t), body, True
    except Exception as e:
        print(f"    ! fetch failed -- {e}", file=sys.stderr)
    return feed_title, feed_text, False   # excerpt-only


def snippet(text: str, n: int = 400) -> str:
    text = " ".join((text or "").split())
    return (text[:n] + "...") if len(text) > n else text


def body_to_blurb(body: str) -> str:
    """Turn extracted Markdown body into a plain-text blurb: drop the leading
    duplicate '# Title' heading and strip Markdown tokens so nothing renders as
    a heading mid-entry."""
    lines = (body or "").splitlines()
    while lines and lines[0].strip().startswith("#"):
        lines.pop(0)
    text = " ".join(" ".join(lines).split())
    return re.sub(r"[#>*_`]", "", text)


def _norm_title(title: str) -> str:
    """Normalize a headline for cross-feed dedupe. Google News appends
    ' - Source', so compare on the leading text only."""
    t = (title or "").split(" - ")[0]
    t = re.sub(r"[^a-z0-9 ]", "", t.lower())
    return " ".join(t.split())[:80]


# Items matching these get a 🔔 flag and feed the "Blog Writing Prompts" block.
HIGHLIGHT_KEYWORDS = [
    "drought", "groundwater", "sgma", "sacramento", "delta", "salinity", "flood",
    "reservoir", "allocation", "water rights", "environmental flow", "recycled water",
    "desalination", "pfas", "enforcement", "fine", "penalty", "order", "settlement",
    "los angeles", "central valley", "sierra nevada", "colorado river", "salmon",
    "habitat", "stormwater", "wastewater", "recharge", "aquifer", "floodplain",
    "watershed", "climate", "algal bloom",
    "tribe", "tribal", "indigenous", "klamath", "yurok", "karuk", "hoopa",
]


def highlight(text: str) -> bool:
    tl = (text or "").lower()
    return any(kw in tl for kw in HIGHLIGHT_KEYWORDS)


def _entry_md(e: dict) -> str:
    flag = "🔔 " if e["flagged"] else ""
    meta = f"*{e['source']}" + (f" -- {e['published']}" if e["published"] else "") + "*"
    lines = [f"### {flag}[{e['title']}]({e['link']})", meta, ""]
    if e["blurb"]:
        lines += [e["blurb"], ""]
    if e["story_rel"]:
        lines.append(f"[Full text ->]({e['story_rel']})")
    return "\n".join(lines).rstrip()


# -- main ---------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description="Build the daily California Water Digest.")
    ap.add_argument("--no-summary", action="store_true", help="Skip the Claude summary")
    ap.add_argument("--max-new", type=int, default=None, help="Cap new stories this run")
    ap.add_argument("--dry-run", action="store_true", help="List new items; fetch nothing")
    ap.add_argument("--no-boards", action="store_true", help="Skip the Water Board agenda scrape")
    args = ap.parse_args()

    cfg = load_feeds()
    seen = load_seen()
    per_feed   = int(cfg.get("max_items_per_feed", 8))
    max_total  = args.max_new if args.max_new is not None else int(cfg.get("max_total_new", 15))

    # 1. Collect candidate items across feeds, newest-first, deduped.
    # Dedupe by URL (across runs, via seen_urls) AND by normalized title
    # (within this run -- the same story often appears under several Google
    # News redirect URLs, which URL-dedupe alone won't catch).
    per_feed_lists = []
    seen_titles = set()
    for feed in cfg.get("feeds", []):
        name, url = feed.get("name", "?"), feed.get("url", "")
        fulltext = feed.get("fulltext", True)
        try:
            entries = parse_feed(url)[:per_feed]
        except Exception as e:
            print(f"  ! feed failed: {name} -- {e}", file=sys.stderr)
            continue
        lst = []
        for e in entries:
            link = (e.get("link") or "").strip()
            if not link or link in seen:
                continue
            tnorm = _norm_title(e.get("title", ""))
            if tnorm and tnorm in seen_titles:
                continue
            seen_titles.add(tnorm)
            lst.append({**e, "source": name, "fulltext": fulltext,
                        "section": feed.get("section", "news")})
        per_feed_lists.append(lst)
        print(f"  + {name}: {len(lst)} new of {len(entries)} fetched", file=sys.stderr)

    # Round-robin across feeds (1 from each, then 2nd from each, ...) so every
    # source is represented rather than the first feeds eating all the slots.
    candidates = []
    i = 0
    while len(candidates) < max_total and any(i < len(l) for l in per_feed_lists):
        for l in per_feed_lists:
            if i < len(l) and len(candidates) < max_total:
                candidates.append(l[i])
        i += 1
    if not candidates:
        print("No new stories. Nothing to build.", file=sys.stderr)
        return

    if args.dry_run:
        print(f"\n{len(candidates)} new item(s) would be processed:")
        for c in candidates:
            print(f"  - [{c['source']}] {c['title']}\n      {c['link']}")
        return

    # 2. Process each candidate: fetch body (if fulltext), summarize, flag, save.
    entries = []   # dicts: section, source, title, link, published, blurb, story_rel, flagged
    for c in candidates:
        link, title, source = c["link"], c["title"], c["source"]
        print(f"  > {source}: {title[:70]}", file=sys.stderr)
        body, summary, story_rel = "", "", None
        feed_text = html_to_text(c.get("content_html", ""))
        if c["fulltext"]:
            ftitle, body, got_full = build_story(c)
            title = ftitle or title
            if got_full and body.strip():
                if not args.no_summary:
                    summary = fs.summarize_for_blog(title, body, link)
                fs.render(title, body, summary, link, save=True)  # writes stories/<file>
                story_rel = f"../stories/{fs.story_filename(title, link)}"
        # Digest entry blurb: Claude summary > full-text snippet > feed excerpt.
        blurb = (summary if (summary and "unavailable" not in summary.lower())
                 else snippet(body_to_blurb(body)) or snippet(feed_text))
        # Demote any Markdown headings inside the blurb (Claude summaries sometimes
        # use "## Key Facts" etc.) so they don't get mistaken for top-level digest
        # section headers by the site's H2-based tab grouping.
        if blurb:
            blurb = re.sub(r"(?m)^#{1,3} ", "#### ", blurb)
        entries.append({
            "section": c.get("section", "news"),
            "source": source,
            "title": title,
            "link": link,
            "published": c.get("published", ""),
            "blurb": blurb,
            "story_rel": story_rel,
            "flagged": highlight(f"{title} {blurb}"),
        })
        seen.add(link)
        time.sleep(1)  # be polite between fetches

    # 3. Assemble the digest page, grouped by section.
    today = datetime.now().strftime("%Y-%m-%d")
    sources = sorted({e["source"] for e in entries})
    flagged_n = sum(1 for e in entries if e["flagged"])
    parts = [
        f"# California Water Digest -- {today}",
        "",
        f"_{len(entries)} item(s) from {len(sources)} source(s); {flagged_n} flagged (🔔) for your blog keywords._",
        "",
    ]
    KNOWN = [("news", "📰 News & Policy"), ("research", "🎓 Research"),
             ("legal", "⚖️ Courts & Legal"), ("tribal", "🪶 California Tribal Water")]
    known_keys = {k for k, _ in KNOWN}
    for key, heading in KNOWN:
        sec = [e for e in entries if e["section"] == key]
        if sec:
            parts += ["---", "", f"## {heading}", "", "\n\n".join(_entry_md(e) for e in sec), ""]
    others = [e for e in entries if e["section"] not in known_keys]
    if others:
        parts += ["---", "", "## 🏢 Other", "", "\n\n".join(_entry_md(e) for e in others), ""]

    # 4. Water Board agendas (State + 9 regional), scraped from verified URLs.
    if not args.no_boards:
        print("Scraping Water Board agendas...", file=sys.stderr)
        try:
            boards = board_agendas.collect()
        except Exception as e:
            print(f"  ! board scrape failed: {e}", file=sys.stderr)
            boards = []
        if boards:
            parts += ["---", "", "## 🏛️ Water Board Agendas", ""]
            for label, page_url in board_agendas.BOARDS:
                bset = [b for b in boards if b["board"] == label]
                if not bset:
                    continue
                parts.append(f"**[{label}]({page_url})**")
                for b in bset:
                    flag = "🔔 " if highlight(b["title"]) else ""
                    parts.append(f"- {flag}[{b['title']}]({b['link']})")
                parts.append("")

    # Blog Writing Prompts -- the flagged items, surfaced for quick angle-picking.
    parts += ["---", "", "## ✍️ Blog Writing Prompts", ""]
    flagged = [e for e in entries if e["flagged"]]
    if flagged:
        parts.append("Flagged items worth writing about today:")
        parts.append("")
        parts += [f"- [{e['title']}]({e['link']})" for e in flagged[:8]]
    else:
        parts.append("_No flagged items today -- scan the digest above for angles._")
    parts.append("")

    # YAML frontmatter so the Astro site's content collection can index these.
    front = [
        "---",
        f"title: {json.dumps(f'California Water Digest — {today}')}",
        f'date: "{today}"',
        f"items: {len(entries)}",
        f"flagged: {flagged_n}",
        "---",
        "",
    ]
    page = "\n".join(front + parts)

    os.makedirs(DIGEST_DIR, exist_ok=True)
    out = os.path.join(DIGEST_DIR, f"digest_{today}.md")
    with open(out, "w") as f:
        f.write(page)
    with open(os.path.join(DIGEST_DIR, "latest.md"), "w") as f:
        f.write(page)

    save_seen(seen)
    print(f"\nWrote {out} ({len(entries)} items).", file=sys.stderr)
    print(out)


if __name__ == "__main__":
    main()
