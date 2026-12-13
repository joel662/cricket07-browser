#!/bin/sh
# After running build_web.sh and make_site.sh, run this to bake your netplay
# server URL into the site so players don't need ?netplay=... in the address.
#
#   ./setup_site.sh <your-worker-url> [site-dir]
#
# Example:
#   ./setup_site.sh https://cricket07-netplay.myname.workers.dev site
#
# After this, anyone who opens the site can click "Play Multiplayer" and it
# just works — no extra URL parameters needed.
set -e
URL=${1:?Usage: setup_site.sh <worker-url> [site-dir]}
DIR=${2:-site}

[ -f "$DIR/loader.js" ] || { echo "No loader.js in $DIR/ — run web/make_site.sh first" >&2; exit 1; }

# The default NETPLAY_BASE falls back to the page's own origin when ?netplay
# is absent. Replace that default so it points at your worker instead.
sed -i "s|params.get('netplay') || './'|params.get('netplay') || '${URL}'|" "$DIR/loader.js"

# Copy vercel.json into the site for Vercel deploys
[ -f vercel.json ] && cp vercel.json "$DIR/"

echo "Done. $DIR/ now points at $URL for multiplayer."
echo "Deploy $DIR/ to Netlify (drag & drop) or Vercel (vercel --prod)."
