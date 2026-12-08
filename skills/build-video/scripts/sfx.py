#!/usr/bin/env python3
"""Sound effects from the ElevenLabs sound generation API, cached by request hash.

  python3 sfx.py <production_dir> [--max-new 5]

Effects come from production.json "sfx": {"whoosh": {"prompt": "...", "dur": 1.0}, ...} and are
written to <production>/sfx/<id>.mp3. The cue sheet (cues.json "sfx") places them; mix.py skips any
effect that has no file. Without a key (ELEVENLABS_KEY_FILE or ELEVENLABS_API_KEY) this exits
cleanly: music-only films use the synthesised UI sounds in score-kit.js instead.
"""
import argparse
import hashlib
import json
import os
import sys
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # works under python -I too
from common import load_production, read_key

MODELS = ["eleven_text_to_sound_v3", "eleven_text_to_sound_v2"]  # first that works


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("production")
    ap.add_argument("--max-new", type=int, default=None, help="at most this many new effects this run")
    a = ap.parse_args()
    prod, cfg, _, _ = load_production(a.production)
    fx = cfg.get("sfx") or {}
    if not fx:
        print("no sfx in production.json: nothing to do")
        return
    out = os.path.join(prod, "sfx")
    os.makedirs(out, exist_ok=True)
    key = read_key("ELEVENLABS_KEY_FILE", "ELEVENLABS_API_KEY")
    cap = a.max_new if a.max_new is not None else cfg.get("budget", {}).get("new_sfx", 5)
    new = 0
    for sid, spec in fx.items():
        mp3, meta = os.path.join(out, f"{sid}.mp3"), os.path.join(out, f"{sid}.json")
        h = hashlib.sha256(json.dumps([spec["prompt"], spec.get("dur")]).encode()).hexdigest()[:16]
        if os.path.exists(meta) and json.load(open(meta)).get("hash") == h and os.path.exists(mp3):
            print("cached   ", sid)
            continue
        if not key:
            print("skipped  ", sid, "(no ElevenLabs key; mix.py will leave it out)")
            continue
        if new >= cap:
            print("skipped  ", sid, f"(cap of {cap} new effects reached)")
            continue
        for model in MODELS:
            body = {"text": spec["prompt"], "duration_seconds": spec.get("dur"), "prompt_influence": spec.get("influence", 0.5), "model_id": model}
            req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128",
                                         data=json.dumps(body).encode(), method="POST",
                                         headers={"xi-api-key": key, "content-type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=180) as r:
                    open(mp3, "wb").write(r.read())
                json.dump({"hash": h, **spec, "model": model}, open(meta, "w"))
                new += 1
                print("generated", sid, model)
                break
            except urllib.error.HTTPError as e:
                print("  error", sid, model, e.code, e.read()[:200].decode(errors="replace"), file=sys.stderr)


if __name__ == "__main__":
    main()
