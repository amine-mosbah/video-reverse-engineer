#!/usr/bin/env python3
"""First pass on a reference video with ffmpeg only: probe, cut detection, a frame per shot, a
storyboard, loudness and silences. Writes a breakdown skeleton for you (or an agent) to fill in.

  python3 shots.py <video> <out_dir> [--threshold 0.3] [--min-shot 0.25]

Writes in <out_dir>:
  breakdown.json   machine-readable facts (schema vre.breakdown.v1, see references/method.md)
  BREAKDOWN.md     the sheet from templates/breakdown.md with the shot table pre-filled
  shots/shot_NN.jpg  the middle frame of each shot; storyboard.jpg  all of them, labelled
Cut detection on motion graphics misses soft transitions (wipes, morphs) and over-counts flashes:
always check it against the contact sheet. For a deeper, model-assisted breakdown see rea-video
(references/rea-video.md).
"""
import argparse
import json
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "templates", "breakdown.md")


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(v):
    r = sh(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate",
            "-of", "json", v])
    d = json.loads(r.stdout)
    vs = next((s for s in d["streams"] if s["codec_type"] == "video"), {})
    num, den = (vs.get("r_frame_rate") or "30/1").split("/")
    w, h = vs.get("width"), vs.get("height")
    from math import gcd
    g = gcd(w, h) if w and h else 1
    return {"file": os.path.basename(v), "duration": round(float(d["format"]["duration"]), 3), "width": w, "height": h,
            "fps": round(int(num) / int(den or 1), 3), "aspect": f"{w // g}:{h // g}" if w else None,
            "has_audio": any(s["codec_type"] == "audio" for s in d["streams"])}


def cuts(v, thr):
    r = sh(["ffmpeg", "-nostdin", "-i", v, "-vf", f"select='gt(scene,{thr})',showinfo", "-an", "-f", "null", "-"])
    return [float(m) for m in re.findall(r"pts_time:([0-9.]+)", r.stderr)]


def audio(v, dur):
    out = {}
    r = sh(["ffmpeg", "-nostdin", "-i", v, "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-"])
    try:
        j = json.loads(r.stderr[r.stderr.rindex("{"): r.stderr.rindex("}") + 1])
        out["lufs"], out["true_peak"], out["lra"] = float(j["input_i"]), float(j["input_tp"]), float(j["input_lra"])
    except ValueError:
        return {"present": False}
    r = sh(["ffmpeg", "-nostdin", "-i", v, "-vn", "-af", "silencedetect=n=-45dB:d=0.4", "-f", "null", "-"])
    starts = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", r.stderr)]
    out["silences"] = [[round(s, 2), round(e, 2)] for s, e in zip(starts, ends + [dur] * (len(starts) - len(ends)))]
    out["present"] = True
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("out")
    ap.add_argument("--threshold", type=float, default=0.3)
    ap.add_argument("--min-shot", type=float, default=0.25)
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "shots"), exist_ok=True)
    src = probe(a.video)
    D = src["duration"]
    bounds = [0.0]
    for t in cuts(a.video, a.threshold):
        if t - bounds[-1] >= a.min_shot and D - t >= a.min_shot:
            bounds.append(round(t, 3))
    bounds.append(D)
    shots = []
    for i, (s, e) in enumerate(zip(bounds, bounds[1:]), 1):
        mid = (s + e) / 2
        f = os.path.join("shots", f"shot_{i:02d}.jpg")
        sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{mid:.3f}", "-i", a.video, "-frames:v", "1",
            "-vf", "scale=480:-2", "-q:v", "3", os.path.join(a.out, f)])
        shots.append({"index": i, "start": round(s, 2), "end": round(e, 2), "duration": round(e - s, 2), "frame": f})
    # storyboard: the shot frames in order, labelled
    lst = os.path.join(a.out, "shots", "list.txt")
    with open(lst, "w") as fh:
        for s in shots:
            fh.write(f"file '{os.path.abspath(os.path.join(a.out, s['frame']))}'\nduration 1\n")
    cols = min(6, len(shots))
    rows = (len(shots) + cols - 1) // cols
    sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-vf",
        f"scale=320:-2,tile={cols}x{rows}:padding=4:color=white", "-frames:v", "1", "-q:v", "4",
        os.path.join(a.out, "storyboard.jpg")])
    os.remove(lst)
    aud = audio(a.video, D) if src["has_audio"] else {"present": False}
    bd = {"schema": "vre.breakdown.v1", "source": src, "shots": shots,
          "cuts_per_10s": round((len(shots) - 1) / D * 10, 2) if D else None,
          "avg_shot_s": round(D / len(shots), 2), "audio": aud,
          "beats": [], "hook": None, "type": [], "motion": [], "music": None, "voice": None, "sfx": [],
          "packaging": {"caption_first_line": None, "cta": None, "hashtags": [], "thumbnail_frame_s": None},
          "made_with": None, "adopt": [], "avoid": []}
    json.dump(bd, open(os.path.join(a.out, "breakdown.json"), "w"), indent=1)
    md = open(TEMPLATE).read()
    rows_md = "\n".join(f"| {s['index']} | {s['start']:.2f} to {s['end']:.2f} | | | | |" for s in shots)
    md = (md.replace("{{FILE}}", src["file"]).replace("{{DURATION}}", f"{D:.1f}")
          .replace("{{SIZE}}", f"{src['width']}x{src['height']}").replace("{{ASPECT}}", str(src["aspect"]))
          .replace("{{FPS}}", str(src["fps"])).replace("{{SHOTS}}", str(len(shots)))
          .replace("{{CUTS10}}", str(bd["cuts_per_10s"])).replace("{{AVGSHOT}}", str(bd["avg_shot_s"]))
          .replace("{{LUFS}}", str(aud.get("lufs", "n/a"))).replace("{{SHOT_ROWS}}", rows_md))
    open(os.path.join(a.out, "BREAKDOWN.md"), "w").write(md)
    print(f"{src['file']}: {D:.1f}s {src['width']}x{src['height']} {src['fps']}fps, {len(shots)} shots, "
          f"{bd['cuts_per_10s']} cuts/10s, loudness {aud.get('lufs', 'n/a')} LUFS -> {a.out}")


if __name__ == "__main__":
    main()
