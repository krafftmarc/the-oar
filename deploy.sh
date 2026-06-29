#!/bin/zsh
# ---------------------------------------------------------------------------
# deploy.sh -- build The Oar and publish ./site/dist to Cloudflare Pages.
#
# Non-interactive (for launchd): needs CLOUDFLARE_API_TOKEN + CLOUDFLARE_ACCOUNT_ID
# in the environment -- put them in ~/.water_digest.env (chmod 600). Run standalone
# (./deploy.sh) or let run_digest.sh call it after the daily digest is built.
# ---------------------------------------------------------------------------

export HOME="/Users/marckrafft"
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"
PROJECT="$HOME/water_digest"
PAGES_PROJECT="theoar"

[ -f "$HOME/.water_digest.env" ] && { set -a; source "$HOME/.water_digest.env"; set +a; }

if [ -z "$CLOUDFLARE_API_TOKEN" ] || [ -z "$CLOUDFLARE_ACCOUNT_ID" ]; then
  echo "  deploy skipped: set CLOUDFLARE_API_TOKEN + CLOUDFLARE_ACCOUNT_ID in ~/.water_digest.env"
  exit 0
fi

cd "$PROJECT/site" || exit 1
echo "  building site..."
npm run build || { echo "  site build FAILED"; exit 1; }

echo "  deploying ./dist to Cloudflare Pages project '$PAGES_PROJECT'..."
# --branch=production pins every deploy to the Production environment regardless
# of local git branch (wrangler defaults to tagging by git branch, which is
# "master" here -- a Preview branch the custom domain won't serve).
npx wrangler pages deploy dist --project-name="$PAGES_PROJECT" --branch=production --commit-dirty=true
