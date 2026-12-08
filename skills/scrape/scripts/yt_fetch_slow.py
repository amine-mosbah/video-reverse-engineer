#!/usr/bin/env python3
"""Fetch full YouTube metadata one video at a time, backing off when YouTube asks for a bot check.

  python3 yt_fetch_slow.py ids.txt --out data/raw/youtube [--delay 4] [--deadline 3600]
Writes <out>/videos/<id>.json. Ids already fetched are skipped.
"""
import argparse
import os
import subprocess
import time

YT = os.environ.get("YTDLP", "yt-dlp")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids")
    ap.add_argument("--out", required=True)
    ap.add_argument("--delay", type=float, default=4)
    ap.add_argument("--deadline", type=float, default=3600, help="stop after this many seconds")
    a = ap.parse_args()
    ids = [l.strip() for l in open(a.ids) if l.strip()]
    end = time.time() + a.deadline
    os.makedirs(os.path.join(a.out, "videos"), exist_ok=True)
    fails = 0
    for vid in ids:
        out = os.path.join(a.out, "videos", f"{vid}.json")
        if os.path.exists(out):
            continue
        while time.time() < end:
            p = subprocess.run([YT, "-J", "--skip-download", "--no-warnings", f"https://www.youtube.com/watch?v={vid}"],
                               capture_output=True, text=True)
            if p.stdout.strip() and p.stdout.strip() != "null":
                open(out, "w").write(p.stdout)
                print("ok", vid, flush=True)
                fails = 0
                break
            if "not a bot" in p.stderr or "429" in p.stderr:
                fails += 1
                wait = min(600, 60 * fails)
                print("blocked", vid, "sleeping", wait, flush=True)
                time.sleep(wait)
            else:
                print("fail", vid, (p.stderr.strip().splitlines() or [""])[-1], flush=True)
                break
        time.sleep(a.delay)
    print("done", flush=True)


if __name__ == "__main__":
    main()
