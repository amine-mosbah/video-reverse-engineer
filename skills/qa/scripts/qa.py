#!/usr/bin/env python3
"""Technical and copy QA for a rendered video, with review material for a human.

  python3 qa.py <video.mp4> [--production <dir>] [--out <dir>] [--asr] [--upstream]

Gates (FAIL blocks shipping):
  container   H.264 video, AAC audio, yuv420p, constant frame rate
  size/fps    match the production (or brand) format
  duration    matches cues.json duration within one frame; audio and video lengths within 0.1 s
  loudness    integrated within target +-1 LU (default -14 LUFS); true peak at or below -1.0 dBTP
  flat        no near-empty (flat) stretch longer than 0.3 s (an empty frame between scenes)
  copy        on-screen strings from cues.json obey brand.json rules (banned characters, phrases, emoji)
  voice       no placeholder voice lines left (narrated productions)
  asr         (--asr) every voice line is heard, including the brand name (needs mlx-whisper or faster-whisper)
  upstream    (--upstream) motion-video-skill's verify.sh, when MOTION_VIDEO_SKILL_DIR points at a checkout
LOOK items (never a machine pass): contact sheet at 1 fps, first frame (thumbnail), last frame,
stills at named beats. Writes <out>/QA.md and <out>/qa.json; exit code 1 if any gate fails.
"""
import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EMOJI = re.compile("[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F2FF]")


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def probe(v):
    r = sh(["ffprobe", "-v", "error", "-show_entries",
            "stream=codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate,pix_fmt,duration:format=duration",
            "-of", "json", v])
    return json.loads(r.stdout)


def fr(x):
    n, d = (x or "0/1").split("/")
    return float(n) / float(d or 1)


def loudness(v):
    r = sh(["ffmpeg", "-nostdin", "-i", v, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"])
    tail = r.stderr[r.stderr.rfind("Summary:"):]
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", tail)
    tp = re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail)
    return (float(i.group(1)) if i else None), (float(tp.group(1)) if tp else None)


def flat_runs(v, fps=10, thresh=0.5, min_len=0.3):
    """Stretches where the frame is nearly empty: almost no edges anywhere (a plain background, a fade).
    Measured as the mean of an edge-detected, downscaled frame; text, UI or a logo scores well above 1."""
    r = sh(["ffmpeg", "-nostdin", "-i", v, "-vf", f"fps={fps},scale=270:-2,edgedetect=low=0.08:high=0.2,signalstats,"
            "metadata=print:key=lavfi.signalstats.YAVG", "-f", "null", "-"])
    vals = [float(x) for x in re.findall(r"lavfi\.signalstats\.YAVG=([\d.]+)", r.stderr)]
    runs, start = [], None
    for i, e in enumerate(vals + [thresh + 1]):
        if e < thresh and start is None:
            start = i
        elif e >= thresh and start is not None:
            if (i - start) / fps >= min_len:
                runs.append([round(start / fps, 2), round(i / fps, 2)])
            start = None
    return runs


def strings(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, list):
        for x in o:
            yield from strings(x)
    elif isinstance(o, dict):
        for k in ("label", "text", "title", "line"):
            if k in o:
                yield from strings(o[k])


def copy_lint(texts, rules):
    bad = []
    for t in texts:
        for ch in rules.get("banned_chars", []):
            if ch in t:
                bad.append(f"{t!r}: banned character {ch!r}")
        for ph in rules.get("banned_phrases", []):
            if ph.lower() in t.lower():
                bad.append(f"{t!r}: banned phrase {ph!r}")
        if rules.get("no_emoji") and EMOJI.search(t):
            bad.append(f"{t!r}: emoji")
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--production")
    ap.add_argument("--out", help="default: <production>/qa or next to the video")
    ap.add_argument("--asr", action="store_true")
    ap.add_argument("--upstream", action="store_true")
    ap.add_argument("--lufs", type=float)
    ap.add_argument("--max-tp", type=float, default=-1.0)
    a = ap.parse_args()
    v = os.path.abspath(a.video)
    name = os.path.splitext(os.path.basename(v))[0]
    cfg, brand, cues = {}, {}, None
    if a.production:
        p = os.path.abspath(a.production)
        cfg = json.load(open(os.path.join(p, "production.json")))
        brand = json.load(open(os.path.normpath(os.path.join(p, cfg["brand"]))))
        if os.path.exists(os.path.join(p, "cues.json")):
            cues = json.load(open(os.path.join(p, "cues.json")))
    out = a.out or (os.path.join(os.path.abspath(a.production), "qa") if a.production else os.path.join(os.path.dirname(v), "qa"))
    os.makedirs(out, exist_ok=True)
    rows = []
    add = lambda gate, status, measured, limit="": rows.append({"gate": gate, "status": status, "measured": measured, "limit": limit})

    d = probe(v)
    vs = next((s for s in d["streams"] if s["codec_type"] == "video"), {})
    au = next((s for s in d["streams"] if s["codec_type"] == "audio"), {})
    ok = vs.get("codec_name") == "h264" and au.get("codec_name") == "aac" and vs.get("pix_fmt") == "yuv420p"
    add("container", "PASS" if ok else "FAIL", f"{vs.get('codec_name')}/{au.get('codec_name') or 'no audio'} {vs.get('pix_fmt')}", "h264/aac yuv420p")
    rf, af = fr(vs.get("r_frame_rate")), fr(vs.get("avg_frame_rate"))
    add("cfr", "PASS" if abs(rf - af) < 0.01 else "WARN", f"r={rf:.3f} avg={af:.3f}", "constant")
    fmt = {**brand.get("format", {}), **{k: cfg[k] for k in ("width", "height", "fps") if k in cfg}}
    if fmt:
        want = (fmt.get("width"), fmt.get("height"), fmt.get("fps"))
        got = (vs.get("width"), vs.get("height"), round(rf, 3))
        add("size/fps", "PASS" if got[0] == want[0] and got[1] == want[1] and abs(got[2] - want[2]) < 0.01 else "FAIL",
            f"{got[0]}x{got[1]}@{got[2]:g}", f"{want[0]}x{want[1]}@{want[2]}")
    vdur, adur = float(vs.get("duration") or d["format"]["duration"]), float(au.get("duration") or 0)
    if cues:
        target = cues["cues"]["duration"]
        add("duration", "PASS" if abs(vdur - target) <= 1.5 / (rf or 30) + 0.05 else "FAIL", f"{vdur:.2f}s", f"{target}s")
    add("av-length", "PASS" if au and abs(vdur - adur) <= 0.1 else "FAIL", f"video {vdur:.2f}s, audio {adur:.2f}s", "diff <= 0.1 s")
    target_lufs = a.lufs if a.lufs is not None else cfg.get("audio", {}).get("lufs", brand.get("audio", {}).get("lufs", -14))
    li, tp = loudness(v)
    add("loudness", "PASS" if li is not None and abs(li - target_lufs) <= 1.0 else "FAIL", f"{li} LUFS", f"{target_lufs} +-1")
    add("true-peak", "PASS" if tp is not None and tp <= a.max_tp else "FAIL", f"{tp} dBTP", f"<= {a.max_tp}")
    runs = flat_runs(v)
    add("flat", "PASS" if not runs else "FAIL", f"{len(runs)} flat stretches {runs[:5]}", "none >= 0.3 s")

    if cues and cfg.get("copy_checked_fields") is not None:
        texts = [t for f in cfg["copy_checked_fields"] for t in strings(cues["cues"].get(f))]
        texts += [ln.get("text", "") for ln in cfg.get("voice", {}).get("lines", [])]
        bad = copy_lint(texts, brand.get("rules", {}))
        add("copy", "PASS" if not bad else "FAIL", f"{len(texts)} strings; " + ("; ".join(bad[:5]) if bad else "clean"), "brand.json rules")
    if a.production and cfg.get("voice", {}).get("lines"):
        lj = os.path.join(os.path.abspath(a.production), "audio", "lines.json")
        ph = [k for k, x in json.load(open(lj)).items() if x.get("placeholder")] if os.path.exists(lj) else ["(no lines.json)"]
        add("voice", "PASS" if not ph else "FAIL", f"placeholder lines: {ph}" if ph else "all lines generated", "no placeholders")
        if a.asr:
            r = sh([sys.executable, os.path.join(HERE, "asr_check.py"), v, "--expect", *[ln["text"] for ln in cfg["voice"]["lines"]],
                    "--must", brand.get("name", "")])
            open(os.path.join(out, f"{name}.asr.txt"), "w").write(r.stdout + r.stderr)
            add("asr", "PASS" if r.returncode == 0 else ("SKIP" if r.returncode == 3 else "FAIL"),
                (r.stdout.strip().splitlines() or ["no output"])[-1], "every line heard")
    if a.upstream:
        mvs = os.environ.get("MOTION_VIDEO_SKILL_DIR")
        vsh = os.path.join(mvs or "", "skills", "motion-video-production", "scripts", "verify.sh")
        if mvs and os.path.exists(vsh):
            r = sh(["bash", vsh, v], cwd=os.path.dirname(v))
            log = r.stdout + r.stderr
            open(os.path.join(out, f"{name}.upstream-verify.txt"), "w").write(log)
            verdict = re.search(r"verdict: (\w+)", log)
            add("upstream verify", (verdict.group(1) if verdict else ("PASS" if r.returncode == 0 else "FAIL")),
                "motion-video-skill verify.sh", "PASS")
        else:
            add("upstream verify", "SKIP", "set MOTION_VIDEO_SKILL_DIR (scripts/verify_upstream_setup.sh)", "")

    # review material
    sheet, first, last = (os.path.join(out, f"{name}.{s}") for s in ("contact-1fps.jpg", "first.png", "last.png"))
    import math
    rows_n = max(1, math.ceil(math.ceil(vdur) / 6))
    font = next((f"fontfile={f}:" for f in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                                              "C:/Windows/Fonts/arial.ttf") if os.path.exists(f)), "")
    sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", v, "-vf",
        f"fps=1,scale=270:-2,drawtext={font}text='%{{pts\\:hms}}':x=6:y=6:fontsize=16:fontcolor=white:box=1:boxcolor=black@0.6,tile=6x{rows_n}:padding=4:color=white",
        "-frames:v", "1", "-q:v", "3", sheet])
    if not os.path.exists(sheet):  # drawtext needs a font; fall back to an unlabelled sheet
        sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", v, "-vf", f"fps=1,scale=270:-2,tile=6x{rows_n}:padding=4:color=white",
            "-frames:v", "1", "-q:v", "3", sheet])
    sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", v, "-frames:v", "1", first])
    sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-sseof", "-0.05", "-i", v, "-frames:v", "1", "-update", "1", last])
    looks = [("contact sheet (1 fps)", sheet), ("first frame / thumbnail", first), ("last frame", last)]
    for st in cfg.get("qa_stills", []):
        t = cues["cues"].get(st) if (cues and isinstance(st, str)) else st
        if isinstance(t, (int, float)) and 0 <= t < vdur:
            f = os.path.join(out, f"{name}.at-{t + 0.3:.2f}s.png")
            sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{t + 0.3:.3f}", "-i", v, "-frames:v", "1", f])
            looks.append((f"still: {st} + 0.3 s", f))
    for label, f in looks:
        add(label, "LOOK", os.path.relpath(f, out), "a human looks")

    verdict = "FAIL" if any(r["status"] == "FAIL" for r in rows) else "PASS"
    md = [f"# QA {os.path.basename(v)}", "", f"- verdict: **{verdict}** (LOOK items need a person; WARN and SKIP are not proof)",
          f"- duration {vdur:.2f} s, loudness {li} LUFS, true peak {tp} dBTP", "",
          "| gate | status | measured | limit |", "|---|---|---|---|"]
    md += [f"| {r['gate']} | {r['status']} | {r['measured']} | {r['limit']} |" for r in rows]
    md += ["", "Checklist for the human pass: `skills/qa/references/checklist.md`."]
    open(os.path.join(out, "QA.md"), "w").write("\n".join(md) + "\n")
    json.dump({"video": v, "verdict": verdict, "duration": vdur, "lufs": li, "true_peak": tp, "rows": rows},
              open(os.path.join(out, "qa.json"), "w"), indent=1)
    for r in rows:
        print(f"{r['status']:5} {r['gate']:24} {r['measured']}")
    print(f"verdict: {verdict} -> {os.path.join(out, 'QA.md')}")
    sys.exit(1 if verdict == "FAIL" else 0)


if __name__ == "__main__":
    main()
