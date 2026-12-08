#!/usr/bin/env python3
"""Speech check: transcribe a film and confirm every voice line is heard (and the brand name).

  python3 asr_check.py <video_or_audio> [--expect "line one" "line two" ...] [--must Acme] [--model ...]

Uses mlx-whisper on Apple silicon (pip install "mlx-whisper==0.4.3"; model
mlx-community/whisper-large-v3-turbo), else faster-whisper (pip install "faster-whisper==1.2.1"; model
large-v3-turbo). Models download once on first use. Exit codes: 0 all heard, 1 something missed,
3 no speech recogniser installed (qa.py reports SKIP).
"""
import argparse
import re
import sys


def transcribe(path, model):
    try:
        import mlx_whisper
        r = mlx_whisper.transcribe(path, path_or_hf_repo=model or "mlx-community/whisper-large-v3-turbo", word_timestamps=False)
        return [(s["start"], s["end"], s["text"].strip()) for s in r["segments"]]
    except ImportError:
        pass
    try:
        from faster_whisper import WhisperModel
        segs, _ = WhisperModel(model or "large-v3-turbo", compute_type="int8").transcribe(path)
        return [(s.start, s.end, s.text.strip()) for s in segs]
    except ImportError:
        print("no speech recogniser: pip install mlx-whisper (Apple silicon) or faster-whisper")
        sys.exit(3)


def words(s):
    return re.findall(r"[a-z0-9']+", s.lower())


def heard(line, said):
    """Share of the line's words found in order in the transcript."""
    want, i, hit = words(line), 0, 0
    for w in want:
        j = i
        while j < len(said) and said[j] != w:
            j += 1
        if j < len(said):
            hit, i = hit + 1, j + 1
    return hit / max(1, len(want))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("media")
    ap.add_argument("--expect", nargs="*", default=[])
    ap.add_argument("--must", nargs="*", default=[])
    ap.add_argument("--model")
    ap.add_argument("--min", type=float, default=0.9, help="share of a line's words that must be heard")
    a = ap.parse_args()
    segs = transcribe(a.media, a.model)
    for s, e, t in segs:
        print(f"[{s:6.2f}-{e:6.2f}] {t}")
    said = words(" ".join(t for _, _, t in segs))
    bad = []
    for ln in a.expect:
        h = heard(ln, said)
        print(f"{'ok  ' if h >= a.min else 'MISS'} {h:4.0%}  {ln}")
        if h < a.min:
            bad.append(ln)
    for w in [m for m in a.must if m]:
        if w.lower() not in said:
            print(f"MISS must hear: {w}")
            bad.append(w)
    print(f"{len(a.expect) - len([b for b in bad if b in a.expect])} of {len(a.expect)} lines heard" + (", missing: " + "; ".join(bad) if bad else ""))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
