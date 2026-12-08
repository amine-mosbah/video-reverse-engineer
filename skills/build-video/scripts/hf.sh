#!/bin/sh
# HyperFrames CLI (Apache 2.0, https://github.com/heygen-com/hyperframes) through npx, pinned, telemetry off.
#   hf.sh render --fps 30 --quality high -o ../renders/out.mp4     (run inside the production's film/ folder)
#   hf.sh snapshot --at 2.0 / hf.sh check --json / hf.sh preview
# Override the version with HYPERFRAMES_VERSION. Needs Node 22.19 or newer.
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1
exec npx --yes "hyperframes@${HYPERFRAMES_VERSION:-0.10.10}" "$@"
