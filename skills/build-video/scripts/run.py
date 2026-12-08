#!/usr/bin/env python3
"""Run a production's pipeline, step by step or end to end.

  python3 run.py <production_dir>                      # every step
  python3 run.py <production_dir> --steps cues,build   # only these
  python3 run.py <production_dir> --from music         # from this step on

Steps, in order:
  voice   voice.py (narrated productions; placeholders when there is no ElevenLabs key)
  cues    the production's own cues.py: timing, typed text, sound effect sheet -> cues.json
  build   build.py: template.html + cues + brand -> film/index.html and film/assets/
  music   render_music.mjs: the coded score -> film/assets/music.wav
  sfx     sfx.py (skipped cleanly without a key)
  mix     mix.py: music, voice, effects, loudness -> film/assets/mix.wav
  render  HyperFrames: film/ -> renders/<slug>.mp4
  qa      the qa skill (if installed next to this one): technical gates, contact sheet, copy lint
"""
import argparse
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # works under python -I too
from common import SKILL, load_production

STEPS = ["voice", "cues", "build", "music", "sfx", "mix", "render", "qa"]
S = os.path.join(SKILL, "scripts")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("production")
    ap.add_argument("--steps")
    ap.add_argument("--from", dest="start")
    ap.add_argument("--quality", default="high", help="HyperFrames render quality (draft, standard, high)")
    a = ap.parse_args()
    prod, cfg, brand, _ = load_production(a.production)
    slug = cfg["slug"]
    fps = cfg.get("fps", brand.get("format", {}).get("fps", 30))
    steps = a.steps.split(",") if a.steps else STEPS[STEPS.index(a.start):] if a.start else STEPS
    py = [sys.executable, "-I"]
    out = os.path.join(prod, "renders", f"{slug}.mp4")
    cmds = {
        "voice": (py + [os.path.join(S, "voice.py"), prod], prod) if cfg.get("voice", {}).get("lines") else None,
        "cues": (py + [os.path.join(prod, "cues.py")], prod),
        "build": (py + [os.path.join(S, "build.py"), prod], prod),
        "music": (["node", os.path.join(S, "render_music.mjs"), prod], prod),
        "sfx": (py + [os.path.join(S, "sfx.py"), prod], prod) if cfg.get("sfx") else None,
        "mix": (py + [os.path.join(S, "mix.py"), prod], prod),
        "render": ([os.path.join(S, "hf.sh"), "render", "--fps", str(fps), "--quality", a.quality, "-o", out],
                   os.path.join(prod, "film")),
    }
    qa = os.path.join(SKILL, "..", "qa", "scripts", "qa.py")
    cmds["qa"] = (py + [qa, out, "--production", prod], prod) if os.path.exists(qa) else None
    for st in steps:
        if st not in STEPS:
            sys.exit(f"unknown step {st}; steps: {', '.join(STEPS)}")
        c = cmds.get(st)
        if not c:
            print(f"== {st}: nothing to do")
            continue
        print(f"== {st}", flush=True)
        if st == "render":
            os.makedirs(os.path.dirname(out), exist_ok=True)
        r = subprocess.run(c[0], cwd=c[1])
        if r.returncode:
            sys.exit(f"step {st} failed (exit {r.returncode})")
    print("done:", ", ".join(steps))


if __name__ == "__main__":
    main()
