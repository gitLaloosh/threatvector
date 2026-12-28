#!/usr/bin/env bash
# Builds the site into _site: what Cloudflare Pages runs on every merge to main (build queue 126; build command "bash tools/site_build.sh",
# output folder "_site"). A failure stops the build and the last good site stays up. The same two steps as .github/workflows/pages.yml:
# our copy of acorn is npm's, byte for byte, then tools/publish.py makes and checks the served copy. Needs bash, Node with npm, Python 3.
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
(cd "$tmp" && npm pack acorn@8.18.0 --silent > /dev/null && tar xzf acorn-8.18.0.tgz)
if ! cmp "$tmp/package/dist/acorn.js" tools/publish/acorn.js; then
  echo "SITE BUILD: tools/publish/acorn.js is not npm's acorn 8.18.0" >&2
  exit 1
fi
python3 -I tools/publish.py --out _site
echo "SITE BUILD: ok"
