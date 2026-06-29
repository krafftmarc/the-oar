---
description: Flip one or more draft posts to live (draft:false) and deploy The Oar
---

Arguments: $ARGUMENTS

`$ARGUMENTS` may be:
- one post path (e.g. `posts/2026-06-25_a-looming-water-crisis.md`),
- several post paths separated by spaces,
- `latest` — the single most recently modified post under `~/water_digest/posts/` that is still `draft: true`,
- `all` — every post under `~/water_digest/posts/` currently marked `draft: true`.

The publication mechanism (confirmed): the Astro site at `site/` builds only posts where
`draft !== true` (`site/src/pages/index.astro` and `site/src/pages/post/[...slug].astro`).
So flipping the flag and running `deploy.sh` is what takes a post live.

Steps:

1. **Resolve the target list.**
   - For explicit path(s): use them as given (relative to `~/water_digest`).
   - For `latest`: list `posts/*.md`, pick the most recently modified file whose frontmatter has `draft: true`.
   - For `all`: every `posts/*.md` whose frontmatter has `draft: true`.
   - If `$ARGUMENTS` is empty, don't guess — ask which post(s) to publish and stop.

2. **Read each target and check frontmatter.**
   - If a file is already `draft: false`, note it as "already live" and exclude it from the flip
     (but it may still be redeployed in step 4). Don't error.
   - If a file doesn't exist or has no `draft:` line, report it and skip it.
   - Watch for leftover scaffolding that shouldn't ship: an editor's-note block, a
     `[General doctrine — needs sourcing ...]` marker, or `*Verify ... before publication.*`
     notes in footnotes. If you find any in a target, **list them and ask the user to confirm**
     before publishing that post — these are signals it isn't finished.

3. **Confirm before flipping when publishing more than one post, or when `all` was used.**
   List exactly which files will go from `draft: true` → `draft: false`, and proceed only on
   approval. A single explicit path needs no extra confirmation. Publishing is outward-facing
   and serves the live site, so err toward confirming.

4. **Flip the flag.** For each confirmed target, edit only the frontmatter line
   `draft: true` → `draft: false`. Change nothing else in the file.

5. **Deploy once** (not per-post):
   ```
   cd ~/water_digest && ./deploy.sh
   ```

6. **Report honestly.** Confirm which flags were flipped, which were already live, and which
   were skipped and why. Relay `deploy.sh`'s actual output — the build result and the
   Cloudflare Pages deploy URL, or the error. If `deploy.sh` exits early because
   `CLOUDFLARE_API_TOKEN` / `CLOUDFLARE_ACCOUNT_ID` aren't set in `~/.water_digest.env`,
   say so plainly — do not claim the post is live.

If the deploy fails, do not revert the draft flags automatically — leave them `draft: false`
(the posts simply aren't live until a deploy succeeds) and tell the user what broke.
