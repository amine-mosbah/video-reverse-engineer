#!/usr/bin/env python3
"""Build a production's film/index.html from its template.html, its cues.json and its brand.

  python3 build.py <production_dir>

Copies into film/assets/: GSAP, three.js and its SVG and environment helpers (from this skill's
node_modules: run `npm ci` in the skill folder once), the brand's fonts and logos, and the
production's own assets/ folder. Then fills the template's placeholders:
  __CUES__        the "cues" object of cues.json (all timing the scenes read)
  __BRAND__       the brand as JSON (name, url, end_line, colors, logo3d)
  __BRAND_CSS__   @font-face rules and :root colour tokens (--paper, --ink, --accent, ...)
  __DURATION__ __WIDTH__ __HEIGHT__ __FPS__ __TITLE__
  any key of cues.json "clips" (for example __C_main__ / __D_main__ for clip starts and durations)
Fails if any __PLACEHOLDER__ is left.
"""
import json
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # works under python -I too
from common import SKILL, load_production

NM = os.path.join(SKILL, "node_modules")
LIBS = {
    "gsap.min.js": "gsap/dist/gsap.min.js",
    "three.min.js": "three/build/three.min.js",
    "SVGLoader.js": "three/examples/js/loaders/SVGLoader.js",
    "RoomEnvironment.js": "three/examples/js/environments/RoomEnvironment.js",
}


def brand_css(brand):
    css = []
    seen = set()
    for role in ("display", "body"):
        f = brand["fonts"][role]
        key = (f["family"], f["file"])
        if key in seen:
            continue
        seen.add(key)
        css.append(f'@font-face {{ font-family: "{f["family"]}"; src: url("assets/fonts/{os.path.basename(f["file"])}"); '
                   f'font-weight: {f.get("weight", "100 900")}; }}')
    tokens = "; ".join(f"--{k.replace('_', '-')}: {v}" for k, v in brand["colors"].items())
    fam = lambda r: f'"{brand["fonts"][r]["family"]}", system-ui, sans-serif'
    css.append(f":root {{ {tokens}; --font-display: {fam('display')}; --font-body: {fam('body')}; }}")
    return "\n      ".join(css)


def main():
    prod, cfg, brand, bdir = load_production(sys.argv[1] if len(sys.argv) > 1 else ".")
    film = os.path.join(prod, "film")
    A = os.path.join(film, "assets")
    for sub in ("js", "fonts", "brand"):
        os.makedirs(os.path.join(A, sub), exist_ok=True)
    for name, rel in LIBS.items():
        src = os.path.join(NM, rel)
        if not os.path.exists(src):
            sys.exit(f"missing {rel}: run `npm ci` in {SKILL}")
        shutil.copy(src, os.path.join(A, "js", name))
    for role in ("display", "body"):
        shutil.copy(os.path.join(bdir, brand["fonts"][role]["file"]), os.path.join(A, "fonts"))
    for v in brand["logo"].values():
        shutil.copy(os.path.join(bdir, v), os.path.join(A, "brand"))
    if brand.get("logo3d", {}).get("svg"):
        shutil.copy(os.path.join(bdir, brand["logo3d"]["svg"]), os.path.join(A, "brand", "logo3d.svg"))
    own = os.path.join(prod, "assets")
    if os.path.isdir(own):
        shutil.copytree(own, A, dirs_exist_ok=True)

    cues = json.load(open(os.path.join(prod, "cues.json")))
    C = cues["cues"]
    fmt = brand.get("format", {})
    W, H, FPS = cfg.get("width", fmt.get("width", 1080)), cfg.get("height", fmt.get("height", 1350)), cfg.get("fps", fmt.get("fps", 30))
    pub = {k: brand.get(k) for k in ("name", "url", "tagline", "end_line", "colors", "logo3d")}
    s = open(os.path.join(prod, "template.html")).read()
    rep = {"__CUES__": json.dumps(C, separators=(",", ":"), ensure_ascii=False),
           "__BRAND__": json.dumps(pub, separators=(",", ":"), ensure_ascii=False),
           "__BRAND_CSS__": brand_css(brand), "__DURATION__": str(C["duration"]),
           "__WIDTH__": str(W), "__HEIGHT__": str(H), "__FPS__": str(FPS), "__TITLE__": cfg.get("title", cfg["slug"])}
    rep.update({k: str(v) for k, v in cues.get("clips", {}).items()})
    for k, v in rep.items():
        s = s.replace(k, v)
    left = sorted(set(re.findall(r"__[A-Z][A-Za-z0-9_]*__", s)))
    if left:
        sys.exit(f"unfilled placeholders in template.html: {left}")
    open(os.path.join(film, "index.html"), "w").write(s)
    print(f"film/index.html built: {C['duration']}s, {W}x{H}@{FPS}")


if __name__ == "__main__":
    main()
