---
description: Fetch every link in a stories/<topic>/sources.md and write a readable per-source abstracts file
---

Argument: a topic slug matching a folder under `~/water_digest/stories/` (e.g. `data-center-water`). Topic: $ARGUMENTS

Steps:
1. Read `~/water_digest/stories/<topic-slug>/sources.md` and extract every markdown link
   (`[Title](url)`), keeping track of which category heading (`## ...`) each one falls under.
2. For each URL, use WebFetch with a prompt like: "Summarize this article in 2-3 sentences
   (abstract), then list 3-5 key facts/figures/findings as bullet points." Run these fetches
   in parallel (multiple tool calls in one message), not sequentially.
3. If a fetch fails (paywall, 403, binary PDF, etc.), don't retry — note it as a failed fetch
   with the reason and move on.
4. Write the results to `~/water_digest/stories/<topic-slug>/abstracts.md`, mirroring the
   same category structure as `sources.md`, with this format per source:
   ```
   ### [Title](url)
   <2-3 sentence abstract>
   - <key fact>
   - <key fact>
   ...
   ```
   For failed fetches use:
   ```
   ### Title
   ⚠️ Fetch failed — <reason>. URL: <url> — try `author.py brief` directly on this one.
   ```
5. Add a final "## Failed fetches — needs manual follow-up" section listing any that failed,
   with the URL and reason, if there were any failures.
6. Include the same frontmatter style as other files in the folder (title, date, source: "web
   fetch summaries of sources.md links", topic).

If `abstracts.md` already exists, merge: keep existing entries for URLs still in sources.md,
add new ones, and don't re-fetch URLs that already have a successful abstract.

Report back: how many sources were summarized vs. failed, and the file path. Don't repeat the
abstracts in chat — they're saved to the file.
