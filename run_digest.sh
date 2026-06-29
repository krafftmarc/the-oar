#!/bin/zsh
# ---------------------------------------------------------------------------
# run_digest.sh -- daily California Water Digest runner (launchd entrypoint)
#
# Loads secrets from ~/.water_digest.env, then builds the digest. This is the
# scheduled job; fetch_story.py is a per-URL helper it (eventually) calls.
# ---------------------------------------------------------------------------

export HOME="/Users/marckrafft"
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"

PROJECT="$HOME/water_digest"
PYTHON="$(command -v python3)"

# Secrets (ANTHROPIC_API_KEY, later MOONSHOT_API_KEY for Kimi) live here,
# NOT in the plist. Create it with:  chmod 600 ~/.water_digest.env
if [ -f "$HOME/.water_digest.env" ]; then
  set -a
  source "$HOME/.water_digest.env"
  set +a
fi

cd "$PROJECT" || exit 1
echo "$(date '+%Y-%m-%d %H:%M:%S')  digest run starting"

# --- digest build ----------------------------------------------------------
# Pulls feeds.json, fetches + summarizes new stories, writes digests/<date>.md.
if "$PYTHON" "$PROJECT/build_digest.py"; then
  echo "  build_digest.py complete"
else
  echo "  build_digest.py exited with errors"
fi

# --- publish to theoar.net (Cloudflare Pages) ------------------------------
# Non-fatal: a deploy failure must not break the digest run. Skips itself if
# Cloudflare creds aren't set (see deploy.sh).
if [ -x "$PROJECT/deploy.sh" ]; then
  echo "  publishing site..."
  "$PROJECT/deploy.sh" && echo "  publish complete" || echo "  publish skipped/failed (non-fatal)"
fi

echo "$(date '+%Y-%m-%d %H:%M:%S')  digest run complete"
