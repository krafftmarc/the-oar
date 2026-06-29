---
description: Append sources from a stories/<topic> folder into a draft post's Sources section
---

Arguments: $ARGUMENTS

The first argument is a path to a draft post (e.g. `posts/2026-06-25_some-title.md`).
The second argument is a topic slug matching a folder under `~/water_digest/stories/`
(e.g. `data-center-water`). If only one argument is given and it's ambiguous which is
the post and which is the topic, infer from context (the post path will contain `posts/`
or end in `.md` and live under `posts/`; the topic will match an existing folder name
under `stories/`).

Steps:
1. Read every `.md` file in `~/water_digest/stories/<topic-slug>/` (the `sources.md`
   roundup plus any individual briefs saved there).
2. Extract all markdown links (`[Title](url)`) from those files, deduped by URL.
3. Read the draft post and check its existing content for any of those URLs already
   present — skip ones already cited.
4. Append (or create, if missing) a `## Sources` section at the bottom of the draft
   post containing the new links as a bullet list, e.g.:
   ```
   ## Sources
   - [Title](url)
   ```
5. Save the edited post in place.

Report back: how many links were added vs. already present, and the post file path.
Don't print the full link list in chat — it's now in the file.
