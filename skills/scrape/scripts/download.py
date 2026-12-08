#!/usr/bin/env python3
"""Download the shortlisted videos for local analysis only.

  python3 download.py data/shortlist.json --out data/videos            # from rank's shortlist
  python3 download.py data/shortlist.json --out data/videos --only v03,v07
  python3 download.py --purge data/videos                                # delete them after analysis

Each shortlist item needs "vid" and either "video_url" (a direct mp4 or an HLS playlist, as Apify
returns for LinkedIn) or a YouTube "url". Direct URLs go through ffmpeg (stream copy); YouTube goes
through yt-dlp at a small size. Platform video URLs are often signed and expire within hours, so
download the same day you scrape. Writes <out>/<vid>.mp4, <out>/<vid>.log and <out>/_index.json.

The files are for frame and sound analysis on your machine. Do not re-upload or share them, and
delete them when the analysis is done (--purge). Keep only your own notes and contact sheets.
"""
import argparse
import glob
import json
import os
import subprocess
import sys

YT = os.environ.get("YTDLP", "yt-dlp")


def get(item, out):
    vid = item["vid"]
    mp4, log = os.path.join(out, f"{vid}.mp4"), os.path.join(out, f"{vid}.log")
    if os.path.exists(mp4) and os.path.getsize(mp4) > 10000:
        return "cached"
    url = item.get("video_url")
    page = item.get("url") or ""
    if not url and ("youtube.com" in page or "youtu.be" in page):
        cmd = [YT, "-q", "--no-warnings", "-f", "bv*[height<=720][vcodec^=avc1]+ba/b[height<=720]/b",
               "--merge-output-format", "mp4", "-o", mp4, page]
    elif url:
        cmd = ["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", url, "-c", "copy", "-movflags", "+faststart", mp4]
    else:
        return "no video url"
    with open(log, "w") as f:
        r = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT)
    return "ok" if r.returncode == 0 and os.path.exists(mp4) else f"failed (see {log})"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("shortlist", nargs="?")
    ap.add_argument("--out", default="data/videos")
    ap.add_argument("--only", help="comma separated vids")
    ap.add_argument("--purge", metavar="DIR", help="delete downloaded videos in DIR and exit")
    a = ap.parse_args()
    if a.purge:
        files = glob.glob(os.path.join(a.purge, "*.mp4"))
        for f in files:
            os.remove(f)
        print(f"deleted {len(files)} videos from {a.purge}")
        return
    if not a.shortlist:
        sys.exit("give a shortlist.json")
    items = json.load(open(a.shortlist))
    only = set(a.only.split(",")) if a.only else None
    os.makedirs(a.out, exist_ok=True)
    index = {}
    for it in items:
        if only and it["vid"] not in only:
            continue
        st = get(it, a.out)
        index[it["vid"]] = {"url": it.get("url"), "status": st}
        print(f"{it['vid']}: {st}", flush=True)
    json.dump(index, open(os.path.join(a.out, "_index.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
