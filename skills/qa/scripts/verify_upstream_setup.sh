#!/usr/bin/env bash
# Optional: fetch motion-video-skill (MIT, https://github.com/unclejobs-ai/motion-video-skill) at a pinned
# commit, for its verify.sh media gates. Nothing from it is vendored here.
#   verify_upstream_setup.sh [dir=.deps/motion-video-skill]
#   export MOTION_VIDEO_SKILL_DIR=<dir>; python3 qa.py <video> --upstream
set -euo pipefail
MVS_COMMIT=${MVS_COMMIT:-e26b9d48248786170656bf6e6c54e37a9dd23657}   # tested on 17 Nov 2026
dir=${1:-.deps/motion-video-skill}
if [ ! -d "$dir/.git" ]; then git clone -q https://github.com/unclejobs-ai/motion-video-skill "$dir"; fi
git -C "$dir" fetch -q origin "$MVS_COMMIT" 2>/dev/null || true
git -C "$dir" checkout -q "$MVS_COMMIT"
echo "motion-video-skill at $(git -C "$dir" rev-parse --short HEAD): export MOTION_VIDEO_SKILL_DIR=$(cd "$dir" && pwd)"
