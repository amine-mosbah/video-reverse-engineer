#!/usr/bin/env python3
"""Cues for a narrated film: the voice is the clock.

Reads audio/lines.json and each line's alignment (audio/<id>.json, from voice.py; placeholders when
there is no ElevenLabs key), places the lines one after another with a gap, and derives word times,
caption groups and scene times from them. Writes cues.json for build.py, the score and mix.py.

  python3 cues.py   -> cues.json  {"cues": {...}, "clips": {...}, "sfx": [], "voice": [{"id", "t"}]}
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "production.json")))
BRAND = json.load(open(os.path.normpath(os.path.join(HERE, CFG["brand"]))))
A = os.path.join(HERE, "audio")
LEAD_IN, GAP, TAIL = 0.5, CFG.get("gap", 0.45), 1.8
MAX_WORDS = 4          # caption group size
BPM = 96               # the score's grid; the voice does not wait for it


def words(al, offset):
    out, cur, s, e = [], "", None, None
    for ch, cs, ce in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if ch.isspace():
            if cur:
                out.append({"w": cur, "t0": round(s + offset, 3), "t1": round(e + offset, 3)})
            cur, s = "", None
            continue
        if s is None:
            s = cs
        cur, e = cur + ch, ce
    if cur:
        out.append({"w": cur, "t0": round(s + offset, 3), "t1": round(e + offset, 3)})
    return out


def groups(ws):
    gs, cur = [], []
    for i, w in enumerate(ws):
        cur.append(w)
        if len(cur) >= MAX_WORDS or re.search(r"[.,?;:]$", w["w"]) or i == len(ws) - 1:
            gs.append({"text": " ".join(x["w"] for x in cur), "t0": cur[0]["t0"], "t1": cur[-1]["t1"], "words": cur})
            cur = []
    return gs


def main():
    meta = json.load(open(os.path.join(A, "lines.json")))
    t, lines, caps, voice = LEAD_IN, [], [], []
    for ln in CFG["voice"]["lines"]:
        m = meta[ln["id"]]
        al = json.load(open(os.path.join(A, f"{ln['id']}.json")))["alignment"]
        ws = words(al, t)
        lines.append({"id": ln["id"], "t0": round(t, 3), "t1": round(t + m["dur"], 3), "screen": ln.get("screen", ""),
                      "end": bool(ln.get("end")), "words": ws})
        voice.append({"id": ln["id"], "t": round(t, 3)})
        if not ln.get("end"):  # the end line is on screen as type; no caption needed
            caps += groups(ws)
        t += m["dur"] + GAP
    for a, b in zip(caps, caps[1:]):
        a["t1"] = round(min(a["t1"] + 0.25, b["t0"] - 0.02), 3)
    if caps:
        caps[-1]["t1"] = round(caps[-1]["t1"] + 0.25, 3)
    D = round(lines[-1]["t1"] + TAIL, 3)
    end = round(lines[-1]["t0"] - 0.35, 3)
    c = {"duration": D, "bpm": BPM, "beat": round(60 / BPM, 5), "lines": lines, "captions": caps, "end": end,
         "screens": [l["screen"] for l in lines if l["screen"]], "endLine": BRAND["end_line"], "url": BRAND["url"],
         "brandName": BRAND["name"], "placeholder": any(m.get("placeholder") for m in meta.values())}
    clips = {"__C_main__": 0, "__D_main__": round(end + 0.4, 3), "__C_end__": round(end - 0.2, 3), "__D_end__": round(D - end + 0.2, 3)}
    json.dump({"cues": c, "clips": clips, "sfx": [], "voice": voice}, open(os.path.join(HERE, "cues.json"), "w"), indent=1, ensure_ascii=False)
    print(f"cues.json: {D}s, {len(lines)} lines, {len(caps)} caption groups" + (" (PLACEHOLDER VOICE)" if c["placeholder"] else ""))
    for l in lines:
        print(f"  {l['id']:4} {l['t0']:6.2f} -> {l['t1']:6.2f}  {' '.join(w['w'] for w in l['words'])}")


if __name__ == "__main__":
    main()
