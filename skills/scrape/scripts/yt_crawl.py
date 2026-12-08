#!/usr/bin/env python3
"""Crawl public YouTube channels and searches with yt-dlp (no API key, no account).

Stage 1 lists each channel's videos and shorts tabs (flat, cheap) and runs the searches.
Stage 2 picks candidates per channel (most viewed, best of the recent window, latest) and fetches
full metadata for them (likes, comments, date, size). Everything is cached under --out, so a re-run
only fetches what is missing.

  python3 yt_crawl.py --config ../assets/apify-inputs/youtube-channels.json --out data/raw/youtube
  python3 normalize.py youtube data/raw/youtube --out data/posts.jsonl --append

YouTube rate limits heavy crawls ("confirm you're not a bot", HTTP 429). If many fetches fail,
run yt_fetch_slow.py on the missing ids later. Respect YouTube's terms: metadata for research only.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

YT = os.environ.get("YTDLP", "yt-dlp")


def run_json(args, cache, timeout=180):
    if os.path.exists(cache):
        try:
            return json.load(open(cache))
        except json.JSONDecodeError:
            pass
    try:
        p = subprocess.run([YT, *args], capture_output=True, text=True, timeout=timeout)
        d = json.loads(p.stdout) if p.stdout.strip() else None
    except (subprocess.TimeoutExpired, json.JSONDecodeError, FileNotFoundError) as e:
        if isinstance(e, FileNotFoundError):
            sys.exit("yt-dlp not found: pip install -r requirements.txt, or set YTDLP=/path/to/yt-dlp")
        d = None
    if d is not None:
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        json.dump(d, open(cache, "w"))
    return d


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--no-full", action="store_true", help="skip stage 2 (full metadata)")
    a = ap.parse_args()
    cfg = json.load(open(a.config))
    per_tab, pick = cfg.get("per_tab", {"videos": 400, "shorts": 200}), cfg.get("pick", {})
    raw = a.out

    jobs = []
    for pool, pc in cfg.get("pools", {}).items():
        for name, cid in (pc.get("channels") or {}).items():
            for kind in ("videos", "shorts"):
                jobs.append((pool, name, cid, kind))

    def tab(j):
        pool, name, cid, kind = j
        cache = os.path.join(raw, "tabs", f"{cid}_{kind}.json")
        d = run_json(["--flat-playlist", "--playlist-items", f"1:{per_tab.get(kind, 200)}", "-J",
                      f"https://www.youtube.com/channel/{cid}/{kind}"], cache)
        if d is not None and d.get("_pool") != pool:
            d["_pool"] = pool
            json.dump(d, open(cache, "w"))
        return j, d

    def search(q):
        safe = re.sub(r"\W+", "_", q)[:60]
        return q, run_json(["--flat-playlist", "-J", f"ytsearch{pick.get('search_n', 25)}:{q}"],
                           os.path.join(raw, "search", f"{safe}.json"))

    with ThreadPoolExecutor(a.workers) as ex:
        tabs = list(ex.map(tab, jobs))
        searches = list(ex.map(search, cfg.get("searches", [])))

    cands = {}
    def add(vid, pool, src):
        if vid and vid not in cands:
            cands[vid] = {"pool": pool, "source": src}

    for (pool, name, cid, kind), d in tabs:
        if not d:
            print("tab failed:", name, kind, file=sys.stderr)
            continue
        ents = [e for e in d.get("entries") or [] if e.get("id")]
        flt = cfg["pools"][pool].get("keyword_filter")
        if flt:
            ents = [e for e in ents if re.search(flt, e.get("title") or "", re.I)]
        print(f"{name:28s} {kind:6s} {len(ents)} entries", file=sys.stderr)
        by_views = sorted(ents, key=lambda e: -(e.get("view_count") or 0))
        recent = sorted(ents[: pick.get("recent_window", 60)], key=lambda e: -(e.get("view_count") or 0))
        for e in by_views[: pick.get("popular", 10)]:
            add(e["id"], pool, f"{name}:{kind}:popular")
        for e in recent[: pick.get("recent_top", 10)]:
            add(e["id"], pool, f"{name}:{kind}:recent_top")
        for e in ents[: pick.get("latest", 4)]:
            add(e["id"], pool, f"{name}:{kind}:latest")
    for q, d in searches:
        ents = sorted([e for e in (d or {}).get("entries") or [] if e.get("id")], key=lambda e: -(e.get("view_count") or 0))
        for e in ents[: pick.get("search_top", 10)]:
            add(e["id"], "search", f"search:{q}")

    os.makedirs(raw, exist_ok=True)
    json.dump(cands, open(os.path.join(raw, "candidates.json"), "w"), indent=1)
    print("candidates:", len(cands), file=sys.stderr)
    if a.no_full:
        return

    def full(vid):
        return run_json(["-J", "--skip-download", "--no-warnings", f"https://www.youtube.com/watch?v={vid}"],
                        os.path.join(raw, "videos", f"{vid}.json"))

    with ThreadPoolExecutor(max(1, a.workers // 2)) as ex:
        res = list(ex.map(full, list(cands)))
    ok = sum(1 for r in res if r)
    print(f"full metadata: {ok} of {len(res)}", file=sys.stderr)
    missing = [v for v, r in zip(cands, res) if not r]
    if missing:
        open(os.path.join(raw, "missing_ids.txt"), "w").write("\n".join(missing) + "\n")
        print(f"{len(missing)} failed; retry slowly: python3 yt_fetch_slow.py {raw}/missing_ids.txt --out {raw}",
              file=sys.stderr)


if __name__ == "__main__":
    main()
