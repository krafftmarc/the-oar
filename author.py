#!/usr/bin/env python3
"""
author.py -- Claude-ASSISTED authoring for the California Water Digest.

You write the posts, in your own voice. Claude assists on request; it never
writes the piece for you. Every command returns material, ideas, or editor's
notes -- not a draft.

Commands:
  author.py suggest [-n N]        Story ideas from the latest digest + stories
  author.py brief <url|file>      A research brief to write FROM (facts, players,
                                  legal angle, citable quotes, open questions)
  author.py sources "<topic>"     Citable facts/quotes/links for a topic, pulled
                                  from your digest + saved stories
  author.py new "<title>"         Scaffold a post in ~/water_digest/posts/
  author.py review <post.md>      Editor's notes on YOUR draft -- fact-check,
                                  weak spots, tightening. Comments, NOT a rewrite.

Add --think to any Claude command for a slower, deeper pass (adaptive thinking).
Needs ANTHROPIC_API_KEY  (e.g.  source ~/.water_digest.env).
"""

import os
import re
import sys
import json
import glob
import argparse
from datetime import date

import requests
import fetch_story as fs   # reuse fetch/extract helpers

BASE        = os.path.dirname(os.path.abspath(__file__))
DIGEST_DIR  = os.path.join(BASE, "digests")
STORIES_DIR = os.path.join(BASE, "stories")
POSTS_DIR   = os.path.join(BASE, "posts")
API_URL     = "https://api.anthropic.com/v1/messages"
MODEL       = os.environ.get("WATER_DIGEST_AUTHOR_MODEL", "claude-opus-4-8")


# -- Claude (raw HTTP, matching the rest of the pipeline) ----------------------

def ask_claude(system: str, user: str, max_tokens: int = 6000, think: bool = False) -> str:
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        sys.exit("ANTHROPIC_API_KEY not set -- run:  source ~/.water_digest.env")
    body = {
        "model": MODEL,
        "max_tokens": max_tokens,
        "system": system,
        "messages": [{"role": "user", "content": user}],
    }
    if think:  # adaptive thinking for harder editorial passes (slower)
        body["thinking"] = {"type": "adaptive"}
    try:
        r = requests.post(API_URL, headers={
            "x-api-key": key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }, json=body, timeout=180)
        r.raise_for_status()
    except Exception as e:
        sys.exit(f"Claude request failed: {e}")
    data = r.json()
    # take only the visible text blocks (ignore any thinking blocks)
    return "\n".join(b["text"] for b in data.get("content", [])
                     if b.get("type") == "text").strip()


# -- corpus helpers ------------------------------------------------------------

def _strip_frontmatter(md: str) -> str:
    if md.startswith("---"):
        end = md.find("\n---", 3)
        if end != -1:
            return md[end + 4:].lstrip()
    return md


def latest_digest() -> str:
    files = sorted(glob.glob(os.path.join(DIGEST_DIR, "digest_*.md")))
    if not files:
        sys.exit("No digests found. Run build_digest.py first.")
    return _strip_frontmatter(open(files[-1]).read())


def search_corpus(topic: str, limit_chars: int = 14000) -> str:
    """Pull digest + story passages mentioning the topic, with source links."""
    terms = [t for t in re.split(r"\W+", topic.lower()) if len(t) > 2]
    if not terms:
        return ""
    chunks = []
    # saved stories (full text)
    for path in sorted(glob.glob(os.path.join(STORIES_DIR, "*.md")), reverse=True):
        raw = open(path).read()
        if any(t in raw.lower() for t in terms):
            fm = {}
            m = re.search(r"^url:\s*(.+)$", raw, re.M)
            if m:
                fm["url"] = m.group(1).strip().strip('"')
            body = _strip_frontmatter(raw)
            chunks.append(f"### STORY: {fm.get('url','')}\n{body[:1500]}")
    # latest digest lines mentioning the topic
    for line in latest_digest().splitlines():
        if any(t in line.lower() for t in terms) and len(line) > 30:
            chunks.append(line.strip())
    return "\n\n".join(chunks)[:limit_chars]


def fetch_source(src: str) -> tuple:
    """(title, body, url) from a URL or a saved-story file path."""
    if src.startswith("http"):
        resp = fs.fetch_url(src)
        if fs.is_pdf(resp, src):
            return os.path.basename(src), fs.extract_pdf_text(resp.content), src
        title, body = fs.extract_article_text(resp.text, src)
        return title, body, src
    if os.path.exists(src):
        raw = open(src).read()
        m = re.search(r'^title:\s*(.+)$', raw, re.M)
        title = (m.group(1).strip().strip('"') if m else os.path.basename(src))
        return title, _strip_frontmatter(raw), ""
    sys.exit("brief: pass a story URL or a path to a saved story .md file")


# -- commands ------------------------------------------------------------------

def cmd_suggest(args):
    digest = latest_digest()
    system = ("You are an editorial assistant to an independent California "
              "water-policy blogger. You help them decide what to write; you "
              "never write the article. Output only the ideas, no preamble.")
    user = (f"From today's source material below, propose {args.n} distinct story "
            "ideas this blogger could write in their own voice.\n\n"
            "For each idea:\n"
            "- **Angle** -- a one-line working headline/framing\n"
            "- **Why now** -- why it's timely or important\n"
            "- **Draw on** -- which item(s) in the digest\n"
            "- **Reporting questions** -- 1-2 things to pursue or verify\n\n"
            "Be specific to the actual items (names, places, numbers). Do NOT "
            f"write any of the posts.\n\n--- DIGEST ---\n{digest[:12000]}")
    print(ask_claude(system, user, 4000, args.think))


def cmd_brief(args):
    title, body, url = fetch_source(args.source)
    if not body.strip():
        sys.exit("Could not extract text from that source.")
    system = ("You are a research assistant to a California water-policy blogger. "
              "You prepare briefing material they will write FROM. You do not "
              "write the article or draft article paragraphs. Output only the brief.")
    user = ("Prepare a research brief on this source. Ground everything in the "
            "source; flag anything you cannot confirm from it. Sections:\n"
            "- **Key facts** -- the specific claims, numbers, dates, places\n"
            "- **Players & agencies** -- who's involved and their stake\n"
            "- **Legal / policy angle** -- laws, regs, rulings, proceedings\n"
            "- **Citable quotes** -- exact quotes worth using, with who said them\n"
            "- **Open questions** -- what to verify or report before publishing\n\n"
            "This is material to write FROM, not a draft.\n\n"
            f"TITLE: {title}\nURL: {url}\n\n--- SOURCE ---\n{body[:14000]}")
    print(ask_claude(system, user, 6000, args.think))


def cmd_sources(args):
    corpus = search_corpus(args.topic)
    if not corpus.strip():
        sys.exit(f"No digest/story material matched '{args.topic}'. "
                 "Run build_digest.py (and fetch some stories) first.")
    system = ("You help a California water blogger find citable material from "
              "their own collected sources. Use only what's provided; never "
              "invent. Don't write the post. Output only the citable items.")
    user = (f"The blogger is writing about: {args.topic}\n\n"
            "From the collected material below, pull the most citable items:\n"
            "- key facts with their specific numbers/dates\n"
            "- direct quotes (with attribution where present)\n"
            "- the source links worth citing\n"
            "Group by relevance and note which source each came from.\n\n"
            f"--- MATERIAL ---\n{corpus}")
    print(ask_claude(system, user, 4000, args.think))


def cmd_new(args):
    os.makedirs(POSTS_DIR, exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", args.title.lower()).strip("-")[:60] or "post"
    today = date.today().isoformat()
    path = os.path.join(POSTS_DIR, f"{today}_{slug}.md")
    if os.path.exists(path):
        sys.exit(f"Already exists: {path}")
    open(path, "w").write(
        "---\n"
        f"title: {json.dumps(args.title)}\n"
        f'date: "{today}"\n'
        "draft: true\n"
        "sources:\n"
        "  # - https://...   (add source URLs; `review` fact-checks against them)\n"
        "---\n\n"
        f"# {args.title}\n\n_Your draft -- write it in your own voice._\n\n"
    )
    rel = os.path.relpath(path, BASE)
    print(f"Created {path}\n\nNext:\n  1. Write the post; list source URLs under `sources:`\n"
          f"  2. author.py review {rel}")


def cmd_review(args):
    if not os.path.exists(args.draft):
        sys.exit(f"Not found: {args.draft}")
    text = open(args.draft).read()
    src_urls = re.findall(r"^\s*-\s*(https?://\S+)", text, re.M)
    sources_text = ""
    for u in src_urls[:4]:
        try:
            _t, body, _u = fetch_source(u)
            sources_text += f"\n\n=== SOURCE: {u} ===\n{body[:6000]}"
        except Exception as e:
            sources_text += f"\n\n=== SOURCE {u}: could not fetch ({e}) ==="
    system = ("You are a sharp, supportive editor for an independent California "
              "water-policy blogger. The author wrote the draft. Help them improve "
              "THEIR piece -- do NOT rewrite it or supply replacement prose. "
              "Preserve their voice; comment so they revise it themselves.")
    src_block = (("--- SOURCES PROVIDED ---" + sources_text) if sources_text else
                 "(No source URLs in frontmatter -- fact-check on internal "
                 "consistency and flag every claim that needs a citation.)")
    user = ("Give editor's notes on this draft. Do NOT rewrite it.\n\n"
            "1. **Fact-check** -- list each factual claim and mark it "
            "Supported / Unsupported / Verify-against-source, citing the source "
            "where possible. Flag anything the sources don't back.\n"
            "2. **Weak spots** -- vague phrasing, unsupported assertions, missing "
            "context or counterpoint.\n"
            "3. **Tightening** -- specific lines to cut or sharpen (describe the "
            "edit; do NOT write the replacement paragraph).\n"
            "4. **Missing angles** -- what a knowledgeable reader would want addressed.\n\n"
            f"--- DRAFT ---\n{text}\n\n{src_block}")
    print(ask_claude(system, user, 6000, args.think))


# -- CLI -----------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description="Claude-assisted authoring (you write; Claude assists).")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("suggest", help="story ideas from the latest digest")
    p.add_argument("-n", type=int, default=5, dest="n")
    p.add_argument("--think", action="store_true")
    p.set_defaults(func=cmd_suggest)

    p = sub.add_parser("brief", help="research brief from a story URL or file")
    p.add_argument("source")
    p.add_argument("--think", action="store_true")
    p.set_defaults(func=cmd_brief)

    p = sub.add_parser("sources", help="citable material for a topic")
    p.add_argument("topic")
    p.add_argument("--think", action="store_true")
    p.set_defaults(func=cmd_sources)

    p = sub.add_parser("new", help="scaffold a post in posts/")
    p.add_argument("title")
    p.set_defaults(func=cmd_new)

    p = sub.add_parser("review", help="editor's notes on your draft")
    p.add_argument("draft")
    p.add_argument("--think", action="store_true")
    p.set_defaults(func=cmd_review)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
