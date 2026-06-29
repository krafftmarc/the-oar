---
description: Web-search a topic and save a categorized source list into the water_digest Obsidian vault
---

Research the topic below by running 2-3 targeted WebSearch queries that cover its different angles (e.g. technical/best-practices, legal/regulatory, active case studies). Topic: $ARGUMENTS

Then create (or reuse, if it already exists) a sub-folder at
`~/water_digest/stories/<short-topic-slug>/` and write the roundup to
`<that-folder>/sources.md`, formatted like this:

```
---
title: "Source roundup: <topic>"
date: "YYYY-MM-DD"
source: "web search compilation"
topic: "<topic>"
---

# Source roundup: <topic>
*Compiled YYYY-MM-DD via web search — not yet briefed individually*

---

## <Category 1>
- [Title](url)
...

## <Category 2>
- [Title](url)
...

---

## Notes
- <2-5 bullet points of key facts/figures/context worth remembering, pulled from the search results>
- None of these have been run through `author.py brief` yet — treat as a reading list, not vetted facts. Brief individually before citing specifics in a post.
```

Group sources into 2-4 sensible categories based on what you actually found (don't force categories that don't fit). If the topic folder already exists with a `sources.md`, merge new findings into it rather than overwriting (keep existing links, add new ones, dedupe).

After saving, tell the user the folder path and a one-line summary of what's in it — don't repeat the whole source list back in chat since it's already saved to the file. Mention that any future briefs on this topic (via `author.py brief <url>`) should be saved as additional files in the same `<short-topic-slug>/` folder, e.g. `<folder>/2026-06-25_<headline-slug>.md`, so everything on the topic stays together.
