#!/usr/bin/env bash
# Optional: install rea-video (Apache 2.0, https://github.com/JuneYaooo/rea-video) from upstream into
# its own virtualenv. Nothing from rea-video is vendored in this repository.
#   rea_video_setup.sh [venv_dir=.deps/rea-video]
# Then:  <venv_dir>/bin/rea-video --help
# Models (about 220 MB for stem separation, more for OCR and speech) download on first use into
# $REA_VIDEO_MODELS (default ~/.cache/rea-video/models). We do not run its install_skill.sh, which
# links itself into global agent folders; use it yourself if you want its own agent skill.
set -euo pipefail
REA_COMMIT=${REA_COMMIT:-601e82b76234690de3101fcf8d43d01956cea1e3}   # tested on 2 Dec 2026
dir=${1:-.deps/rea-video}
command -v uv >/dev/null || { echo "needs uv (https://docs.astral.sh/uv/) or adapt to python -m venv + pip"; exit 1; }
uv venv -q --python 3.12 "$dir"
uv pip install -q --python "$dir/bin/python" "rea-video[ocr] @ git+https://github.com/JuneYaooo/rea-video@${REA_COMMIT}"
# its OCR extra pulls the GUI opencv build, which shadows the headless one: put headless back
uv pip uninstall -q --python "$dir/bin/python" opencv-python || true
uv pip install -q --python "$dir/bin/python" --reinstall --no-deps "opencv-python-headless>=4.8,<5"
"$dir/bin/rea-video" --help >/dev/null && echo "rea-video ready: $dir/bin/rea-video"
