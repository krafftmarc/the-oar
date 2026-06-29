---
description: Convert a .docx into the Obsidian vault as a draft post, pre-site-launch
---

Argument: a path to a .docx file. Path: $ARGUMENTS

Steps:
1. Confirm the file exists at the given path.
2. Derive a slug from the filename (lowercase, spaces to hyphens, strip punctuation)
   and use today's date (YYYY-MM-DD).
3. Run pandoc to convert it into the vault:
   ```
   pandoc "<docx path>" -o ~/water_digest/posts/<date>_<slug>.md --wrap=none \
     --extract-media=~/water_digest/posts/media
   ```
4. Read the converted file. Prepend standard frontmatter matching other posts in
   `~/water_digest/posts/`:
   ```
   ---
   title: "<best-guess title from the doc's first heading/line>"
   date: <date>
   draft: true
   sources:
   ---
   ```
   Don't otherwise rewrite or "clean up" the body — the conversion should be left as-is
   (footnotes, blockquotes, headers) since Pandoc's output already renders correctly in
   Obsidian without needing any extra plugins.
5. If pandoc reports extracted media, confirm the image links in the .md point at the
   `media/` folder correctly.
6. Tell the user the saved file path and remind them: flip `draft: true` to `draft: false`
   in the frontmatter once it's ready to go live (pre-launch, so nothing publishes until
   that flag flips and the site deploys).

Don't print the converted body back in chat — it's saved to the file, just confirm success
and the path.
