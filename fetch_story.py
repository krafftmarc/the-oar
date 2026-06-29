#!/usr/bin/env python3
"""
fetch_story.py  —  California Water Digest companion

Fetches and renders the full text of any story URL from your digest.
Handles regular web articles, PDFs, and government board agenda pages.

Usage:
    python3 fetch_story.py <URL>
    python3 fetch_story.py <URL> --save        # save to ~/water_digests/stories/
    python3 fetch_story.py <URL> --no-summary  # skip the AI summary

The story is printed to stdout as clean Markdown and optionally saved.
"""

import sys
import os
import re
import json
import hashlib
import argparse
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from urllib.parse import urlparse

# -- Optional dependencies (graceful fallback if missing) --------------------

try:
    from readability import Document as ReadabilityDoc
    HAS_READABILITY = True
except ImportError:
    HAS_READABILITY = False

try:
    import pdfplumber
    HAS_PDF = True
except ImportError:
    HAS_PDF = False

STORIES_DIR       = os.path.expanduser("~/water_digest/stories")
ANTHROPIC_API_URL = "https://api.anthropic.com/v1/messages"
CLAUDE_MODEL      = "claude-sonnet-4-6"   # see model note in README

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0 Safari/537.36"
    )
}

# -- Fetch helpers ------------------------------------------------------------

def fetch_url(url: str) -> requests.Response:
    r = requests.get(url, headers=HEADERS, timeout=20, allow_redirects=True)
    r.raise_for_status()
    return r


def is_pdf(response: requests.Response, url: str) -> bool:
    ct = response.headers.get("Content-Type", "")
    return "pdf" in ct.lower() or url.lower().endswith(".pdf")


def extract_pdf_text(content: bytes) -> str:
    if not HAS_PDF:
        return ("(Install pdfplumber to read PDFs:  "
                "pip3 install pdfplumber --break-system-packages)")
    import io
    import pdfplumber
    text_parts = []
    with pdfplumber.open(io.BytesIO(content)) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                text_parts.append(t)
    return "\n\n".join(text_parts)


def extract_article_text(html: str, url: str) -> tuple[str, str]:
    """Return (title, body_markdown) from HTML."""

    # 1. Try readability for clean article extraction
    if HAS_READABILITY:
        doc = ReadabilityDoc(html)
        title = doc.title() or ""
        clean_html = doc.summary()
        soup = BeautifulSoup(clean_html, "html.parser")
    else:
        soup = BeautifulSoup(html, "html.parser")
        title_tag = soup.find("title")
        title = title_tag.get_text(strip=True) if title_tag else ""

    # 2. Convert to Markdown-ish plain text
    # Remove nav, footer, aside, scripts, styles
    for tag in soup(["nav", "footer", "aside", "script", "style",
                     "header", "form", "button", "figure"]):
        tag.decompose()

    lines = []
    for el in soup.find_all(["h1", "h2", "h3", "h4", "p", "li", "blockquote", "pre"]):
        text = el.get_text(separator=" ", strip=True)
        if not text or len(text) < 20:
            continue
        tag = el.name
        if tag == "h1":
            lines.append(f"# {text}")
        elif tag == "h2":
            lines.append(f"## {text}")
        elif tag in ("h3", "h4"):
            lines.append(f"### {text}")
        elif tag == "li":
            lines.append(f"- {text}")
        elif tag == "blockquote":
            lines.append(f"> {text}")
        elif tag == "pre":
            lines.append(f"```\n{text}\n```")
        else:
            lines.append(text)

    body = "\n\n".join(lines)

    # Clean up excessive blank lines
    body = re.sub(r"\n{3,}", "\n\n", body)
    return title, body


# -- Government page specialist -----------------------------------------------

def extract_gov_board_page(html: str, url: str) -> tuple[str, str]:
    """
    For waterboards.ca.gov agenda/meeting pages, extract the structured
    list of agenda items, documents, and links rather than prose.
    """
    soup = BeautifulSoup(html, "html.parser")
    title_tag = soup.find(["h1", "h2"])
    title = title_tag.get_text(strip=True) if title_tag else urlparse(url).path

    lines = [f"# {title}", f"_Source: {url}_", ""]

    # Grab all links that look like documents or agenda items
    DOC_KEYWORDS = [
        "agenda", "minutes", "order", "decision", "resolution",
        "notice", "report", "hearing", "meeting", "staff report",
        "item", "attachment", "exhibit", ".pdf",
    ]
    seen = set()
    for a in soup.find_all("a", href=True):
        text = a.get_text(strip=True)
        href = a["href"]
        if not text or len(text) < 5:
            continue
        if any(kw in text.lower() or kw in href.lower() for kw in DOC_KEYWORDS):
            if not href.startswith("http"):
                from urllib.parse import urljoin
                href = urljoin(url, href)
            if href not in seen:
                seen.add(href)
                lines.append(f"- [{text}]({href})")

    # Also grab any date/topic headings
    for tag in soup.find_all(["h2", "h3", "h4"]):
        text = tag.get_text(strip=True)
        if text and len(text) > 4:
            lines.append(f"\n## {text}")

    return title, "\n".join(lines)


# -- AI summary ---------------------------------------------------------------

def summarize_for_blog(title: str, body: str, url: str) -> str:
    """Call Claude to generate a blogger-oriented reading summary."""
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return "(AI summary unavailable: ANTHROPIC_API_KEY not set)"

    excerpt = body[:8000]  # keep the prompt manageable; Sonnet has plenty of room
    prompt = (
        "You are helping a California water policy blogger read a full article.\n\n"
        f"Article title: {title}\n"
        f"Source URL: {url}\n\n"
        f"Article text (may be truncated):\n{excerpt}\n\n"
        "Write a structured reading summary with these sections:\n"
        "**Key Facts** -- 3-5 bullet points of the most important factual claims.\n"
        "**Who Is Affected** -- which agencies, communities, tribes, or ecosystems.\n"
        "**Policy/Legal Angle** -- relevant laws, regulations, or court decisions mentioned.\n"
        "**Blog Angles** -- 2-3 specific story angles or questions this raises for a water blogger.\n\n"
        "Be concise and specific. Use the actual names, numbers, and places from the article."
    )
    try:
        resp = requests.post(
            ANTHROPIC_API_URL,
            headers={
                "x-api-key": api_key,                # required -- was missing
                "anthropic-version": "2023-06-01",   # required -- was missing
                "content-type": "application/json",
            },
            json={
                "model":      CLAUDE_MODEL,
                "max_tokens": 1024,                  # 4-section format needs the room
                "messages":   [{"role": "user", "content": prompt}],
            },
            timeout=60,
        )
        resp.raise_for_status()
        data = resp.json()
        return next(
            (b["text"] for b in data.get("content", []) if b.get("type") == "text"),
            "",
        ).strip()
    except Exception as e:
        return f"(AI summary unavailable: {e})"


# -- Output -------------------------------------------------------------------

def render(title: str, body: str, summary: str, url: str, save: bool) -> str:
    today = datetime.now().strftime("%Y-%m-%d %H:%M")
    parts = [
        "---",
        f"title: {json.dumps(title or '(untitled)')}",
        f'date: "{datetime.now().strftime("%Y-%m-%d")}"',
        f"source: {json.dumps(urlparse(url).netloc)}",
        f"url: {json.dumps(url)}",
        "---",
        "",
        f"# {title}",
        f"*Fetched {today} from [{urlparse(url).netloc}]({url})*",
        "",
    ]
    if summary:
        parts += ["---", "## Reading Summary *(AI-generated)*", "", summary, ""]
    parts += ["---", "## Full Text", "", body]

    md = "\n".join(parts)

    if save:
        os.makedirs(STORIES_DIR, exist_ok=True)
        path = os.path.join(STORIES_DIR, story_filename(title, url))
        with open(path, "w") as f:
            f.write(md)
        print(f"\nSaved to: {path}\n", file=sys.stderr)

    return md


def story_filename(title: str, url: str = "") -> str:
    """Deterministic, collision-resistant filename for a saved story.

    A short hash of the URL is appended so two stories with the same (or empty)
    title on the same day don't overwrite each other.
    """
    safe = re.sub(r"[^\w\-]", "_", (title or "")[:60]).strip("_") or "story"
    tag = ("_" + hashlib.sha1(url.encode("utf-8")).hexdigest()[:8]) if url else ""
    return f"{datetime.now().strftime('%Y-%m-%d')}_{safe}{tag}.md"


# -- Main ---------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Fetch a full story from your California Water Digest."
    )
    parser.add_argument("url", help="Story URL (copy from digest)")
    parser.add_argument("--save",       action="store_true", help="Save to ~/water_digest/stories/")
    parser.add_argument("--no-summary", action="store_true", help="Skip the AI reading summary")
    args = parser.parse_args()

    url = args.url.strip()
    print(f"Fetching: {url}", file=sys.stderr)

    try:
        response = fetch_url(url)
    except Exception as e:
        print(f"Error fetching URL: {e}", file=sys.stderr)
        sys.exit(1)

    # -- Choose extraction strategy -------------------------------------------
    if is_pdf(response, url):
        print("Detected PDF -- extracting text...", file=sys.stderr)
        title = os.path.basename(urlparse(url).path).replace("-", " ").replace("_", " ")
        body  = extract_pdf_text(response.content)

    elif "waterboards.ca.gov" in url and any(
        kw in url for kw in ["agendas", "board_info", "board_meetings"]
    ):
        print("Detected Water Board agenda page...", file=sys.stderr)
        title, body = extract_gov_board_page(response.text, url)

    else:
        print("Extracting article text...", file=sys.stderr)
        title, body = extract_article_text(response.text, url)

    # -- AI summary -----------------------------------------------------------
    summary = ""
    if not args.no_summary and body.strip():
        print("Generating reading summary...", file=sys.stderr)
        summary = summarize_for_blog(title, body, url)

    # -- Render & output ------------------------------------------------------
    md = render(title, body, summary, url, save=args.save)
    print(md)


if __name__ == "__main__":
    main()
