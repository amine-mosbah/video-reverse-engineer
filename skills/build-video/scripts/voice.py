#!/usr/bin/env python3
"""Voiceover lines with ElevenLabs text to speech (with character timestamps), cached by request hash.

  python3 voice.py <production_dir> [--only N1,N2] [--max-chars 4000] [--placeholder]

Lines come from production.json "voice.lines": [{"id": "N1", "text": "...", "tts_text": optional}].
Voice id, model, settings and seed come from the brand's "voice" block (production.json "voice" may
override them). The key is read from the file named in ELEVENLABS_KEY_FILE, or from
ELEVENLABS_API_KEY. It is never printed or written.

Writes audio/<id>.mp3 + audio/<id>.json (text, alignment, request hash) and audio/lines.json.
A cached line (same voice, model, settings, seed and text) is never billed again.

No key, or --placeholder: each uncached line gets a silent placeholder whose length is estimated
from the word count at the brand's pace, with evenly spaced word timings. The film can be timed,
built and previewed; qa flags the placeholder so it cannot ship by accident.
"""
import argparse
import base64
import hashlib
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # works under python -I too
from common import load_production, read_key


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def placeholder(text, wps, out_wav):
    words = text.split()
    dur = round(len(words) / wps + 0.35, 3)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                    "-t", str(dur), out_wav], check=True)
    chars, starts, ends = [], [], []
    per = (dur - 0.35) / max(1, len(text))
    for i, ch in enumerate(text):
        chars.append(ch); starts.append(round(0.1 + i * per, 3)); ends.append(round(0.1 + (i + 1) * per, 3))
    return {"characters": chars, "character_start_times_seconds": starts, "character_end_times_seconds": ends}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("production")
    ap.add_argument("--only", help="comma separated line ids to (re)generate")
    ap.add_argument("--max-chars", type=int, default=None, help="refuse to bill more than this many characters this run")
    ap.add_argument("--placeholder", action="store_true", help="never call the API; placeholders for uncached lines")
    a = ap.parse_args()
    prod, cfg, brand, _ = load_production(a.production)
    vc = {**brand.get("voice", {}), **cfg.get("voice", {})}
    lines = vc.get("lines", [])
    if not lines:
        print("no voice lines in production.json: nothing to do")
        return
    out = os.path.join(prod, "audio")
    os.makedirs(out, exist_ok=True)
    key = None if a.placeholder else read_key("ELEVENLABS_KEY_FILE", "ELEVENLABS_API_KEY")
    if key and not vc.get("voice_id"):
        sys.exit("set voice.voice_id in brand.json (or production.json) before generating")
    only = set(a.only.split(",")) if a.only else None
    max_chars = a.max_chars if a.max_chars is not None else cfg.get("budget", {}).get("tts_chars", 4000)
    wps = sum(vc.get("words_per_second", [1.8, 2.2])) / 2
    body_base = {"model_id": vc.get("model", "eleven_v3"), "voice_settings": vc.get("settings", {})}
    todo = []
    for ln in lines:
        text = ln.get("tts_text") or ln["text"]
        body = {**body_base, "text": text, "seed": ln.get("seed", vc.get("seed", 1))}
        h = hashlib.sha256(json.dumps([vc.get("voice_id"), body], sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]
        meta = os.path.join(out, f"{ln['id']}.json")
        cached = os.path.exists(meta) and json.load(open(meta)).get("hash") == h
        todo.append((ln, text, body, h, cached))
    bill = sum(len(t) for ln, t, b, h, c in todo if not c and (only is None or ln["id"] in only))
    if key and bill > max_chars:
        sys.exit(f"this run would bill {bill} characters, above the cap of {max_chars}; raise --max-chars or use --only")
    billed, summary = 0, {}
    for ln, text, body, h, cached in todo:
        lid = ln["id"]
        meta, mp3, wav = (os.path.join(out, f"{lid}{e}") for e in (".json", ".mp3", ".wav"))
        if cached:
            print(f"cached      {lid}")
        elif key and (only is None or lid in only):
            req = urllib.request.Request(
                f"https://api.elevenlabs.io/v1/text-to-speech/{vc['voice_id']}/with-timestamps?output_format=mp3_44100_128",
                data=json.dumps(body).encode(), method="POST", headers={"xi-api-key": key, "content-type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=180) as r:
                    d = json.loads(r.read())
            except urllib.error.HTTPError as e:
                sys.exit(f"ElevenLabs error {e.code}: {e.read()[:300].decode(errors='replace')}")
            open(mp3, "wb").write(base64.b64decode(d["audio_base64"]))
            if os.path.exists(wav):
                os.remove(wav)
            json.dump({"hash": h, "id": lid, "text": ln["text"], "tts_text": text, "placeholder": False,
                       "alignment": d.get("normalized_alignment") or d.get("alignment")}, open(meta, "w"), ensure_ascii=False)
            billed += len(text)
            print(f"generated   {lid} ({len(text)} chars)")
        else:
            al = placeholder(text, wps, wav)
            json.dump({"hash": None, "id": lid, "text": ln["text"], "tts_text": text, "placeholder": True, "alignment": al},
                      open(meta, "w"), ensure_ascii=False)
            print(f"placeholder {lid} (no key: silent, estimated timing)")
        f = mp3 if os.path.exists(mp3) and not json.load(open(meta)).get("placeholder") else wav
        summary[lid] = {"text": ln["text"], "file": os.path.basename(f), "dur": round(duration(f), 3),
                        "placeholder": json.load(open(meta)).get("placeholder", False)}
    json.dump(summary, open(os.path.join(out, "lines.json"), "w"), ensure_ascii=False, indent=1)
    print(f"characters billed this run: {billed}")


if __name__ == "__main__":
    main()
