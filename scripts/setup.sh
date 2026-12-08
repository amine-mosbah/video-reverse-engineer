#!/usr/bin/env bash
# One-time setup: Node packages for the skills that need them, a headless Chrome, and a check of the
# other tools. Safe to re-run. Installs nothing globally except the Chrome build in ~/.cache/puppeteer.
#   scripts/setup.sh            # required parts
#   scripts/setup.sh --python   # also a .venv with requirements.txt (yt-dlp, fonttools)
set -euo pipefail
cd "$(dirname "$0")/.."
ok() { printf '  ok    %s\n' "$1"; }
miss() { printf '  MISS  %s\n' "$1"; missing=1; }
missing=0

echo "checking tools"
command -v node >/dev/null && node -e 'const [a,b]=process.versions.node.split(".").map(Number);process.exit(a>22||(a===22&&b>=19)?0:1)' \
  && ok "node $(node -v)" || miss "node 22.19 or newer (https://nodejs.org)"
command -v python3 >/dev/null && python3 -c 'import sys;sys.exit(0 if sys.version_info>=(3,10) else 1)' \
  && ok "$(python3 --version)" || miss "python 3.10 or newer"
command -v ffmpeg >/dev/null && ok "$(ffmpeg -version | head -1 | cut -d' ' -f1-3)" || miss "ffmpeg and ffprobe (brew install ffmpeg / apt install ffmpeg)"
command -v ffprobe >/dev/null || miss "ffprobe"
[ "$missing" = 0 ] || { echo "install the missing tools, then re-run"; exit 1; }

echo "node packages"
for s in build-video image-posts; do (cd "skills/$s" && npm ci --no-audit --no-fund --silent) && ok "skills/$s"; done

echo "headless chrome"
if [ -n "${CHROME_PATH:-}" ] && [ -x "$CHROME_PATH" ]; then ok "CHROME_PATH=$CHROME_PATH"
else npx --yes @puppeteer/browsers@3.3.1 install chrome-headless-shell@152.0.7977.54 --path "$HOME/.cache/puppeteer" >/dev/null && ok "chrome-headless-shell 152.0.7977.54"; fi

echo "hyperframes (first run downloads it through npx)"
skills/build-video/scripts/hf.sh --version >/dev/null 2>&1 && ok "hyperframes $(skills/build-video/scripts/hf.sh --version 2>/dev/null | tail -1)" || miss "hyperframes via npx (needs network on first run)"

if [ "${1:-}" = "--python" ]; then
  echo "python extras"
  python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt && ok ".venv with requirements.txt"
fi
echo "done. Try: scripts/demo.sh"
