#!/usr/bin/env bash
# Build every demo output with no API keys: the acme-week film (music only), the acme-focus image post,
# and the showcase page that lists them. Run scripts/setup.sh once first.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 skills/build-video/scripts/run.py productions/acme-week
node skills/image-posts/scripts/shot.mjs posts/acme-focus/post.json
python3 skills/showcase/scripts/build_showcase.py showcase/manifest.json --strict
echo
echo "film:     productions/acme-week/renders/acme-week.mp4"
echo "qa:       productions/acme-week/qa/QA.md"
echo "post:     posts/acme-focus/out/post.png"
echo "showcase: showcase/site/index.html"
