#!/usr/bin/env python3
"""Share of sampled frames with a visible human face, per video: a cheap "nobody on camera" screen.

  python3 -I faces.py <videos_dir> <out.json> [--samples 16]
Needs opencv-python-headless (requirements-optional.txt). Haar cascades miss small or turned faces,
so treat 0.0 as "probably no presenter", not proof.
"""
import argparse
import json
import os

import cv2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--samples", type=int, default=16)
    a = ap.parse_args()
    front = cv2.CascadeClassifier(os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml"))
    prof = cv2.CascadeClassifier(os.path.join(cv2.data.haarcascades, "haarcascade_profileface.xml"))
    res = {}
    for f in sorted(os.listdir(a.src)):
        if not f.lower().endswith((".mp4", ".mov", ".webm", ".mkv")):
            continue
        cap = cv2.VideoCapture(os.path.join(a.src, f))
        n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
        hits = 0
        for i in range(a.samples):
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(n * (i + 0.5) / a.samples))
            ok, fr = cap.read()
            if not ok:
                continue
            g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
            g = cv2.resize(g, (int(g.shape[1] * 480 / g.shape[0]), 480))
            if len(front.detectMultiScale(g, 1.1, 6, minSize=(48, 48))) or len(prof.detectMultiScale(g, 1.1, 6, minSize=(48, 48))):
                hits += 1
        res[os.path.splitext(f)[0]] = round(hits / a.samples, 2)
    json.dump(res, open(a.out, "w"), indent=1)
    print(json.dumps(res))


if __name__ == "__main__":
    main()
