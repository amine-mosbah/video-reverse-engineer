#!/usr/bin/env python3
"""Rank posts by how much better they did than their own account usually does.

Reads one or more posts.jsonl files (scrape skill schema) and writes:
  library.csv     every post with its engagement metrics (full caption text, line breaks kept)
  shortlist.json  the posts worth reverse engineering, each with a short id (v01, v02, ...)

Metrics (references/rubric.md, Part A):
  E      = likes + 2*comments + 3*shares            (weights configurable)
  basis  = views on platforms that expose them (YouTube), else E
  lift   = basis / median basis of the same account's own posts (needs >= min_baseline posts)
  R      = E per 1,000 followers, when the follower count is known
  engagement_score = mean of the post's percentile on R (whole library) and on lift (within account)

  python3 build_library.py data/posts.jsonl --out-dir data [--config assets/rank-config.json] [--now 2026-12-01]
"""
import argparse
import csv
import json
import os
import re
import statistics as st
from collections import defaultdict
from datetime import date

DEFAULTS = {
    "weights": {"likes": 1, "comments": 2, "shares": 3},
    "views_platforms": ["youtube"],
    "min_age_days": 7,
    "min_baseline": 5,
    "confound_regex": r"acqui|partnership|partnered with|summit|conference|booth|award|named (a|the)|magic quadrant|"
                      r"we.re hiring|i.m hiring|join us|webinar|thank(s| you)|recap|keynote|podcast|anniversary|"
                      r"funding|raised|series [a-d]\b|rebrand|new look",
    "relevant_regex": None,
    "relevant_sources": [],
    "shortlist": {"media": ["video", "short"], "per_source": 15, "max_confound_share": 0.2, "min_basis": 0},
}

COLS = ["id", "platform", "source", "account", "author", "author_type", "is_repost", "date", "age_days", "media",
        "duration_s", "likes", "comments", "shares", "views", "E", "basis", "account_followers", "account_median",
        "lift", "R_per_1k", "engagement_score", "confound", "relevant", "url", "video_url", "thumb_url", "query", "text"]


def load_config(path):
    cfg = json.loads(json.dumps(DEFAULTS))
    if path:
        user = json.load(open(path))
        for k, v in user.items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                cfg[k].update(v)
            else:
                cfg[k] = v
    return cfg


def pct(vals, v):
    return 100 * sum(x <= v for x in vals) / len(vals)


def build(posts, cfg, now):
    w = cfg["weights"]
    conf = re.compile(cfg["confound_regex"], re.I) if cfg.get("confound_regex") else None
    rel = re.compile(cfg["relevant_regex"], re.I) if cfg.get("relevant_regex") else None
    rows = []
    for p in posts:
        l, c, s = p.get("likes") or 0, p.get("comments") or 0, p.get("shares") or 0
        E = w["likes"] * l + w["comments"] * c + w["shares"] * s
        use_views = p.get("platform") in cfg["views_platforms"] and p.get("views") is not None
        age = (now - date.fromisoformat(p["date"])).days if p.get("date") else None
        text = p.get("text") or ""
        rows.append({**{k: p.get(k) for k in COLS if k in p}, "E": E, "basis": p["views"] if use_views else E,
                     "age_days": age, "confound": bool(conf and conf.search(text)),
                     "relevant": bool(rel.search(text)) if rel and p.get("source") in cfg["relevant_sources"] else True})
    # account baseline: own posts only (a repost reached someone else's audience)
    base = defaultdict(list)
    for r in rows:
        if not r.get("is_repost"):
            base[(r.get("platform"), r.get("account"))].append(r["basis"])
    for r in rows:
        b = base.get((r.get("platform"), r.get("account")))
        m = st.median(b) if b and len(b) >= cfg["min_baseline"] else None
        r["account_median"] = m
        r["lift"] = round(r["basis"] / m, 2) if m and not r.get("is_repost") else None
        f = r.get("account_followers")
        r["R_per_1k"] = round(r["E"] / f * 1000, 2) if f else None
    Rs = [r["R_per_1k"] for r in rows if r["R_per_1k"] is not None]
    lifts = defaultdict(list)
    for r in rows:
        if r["lift"] is not None:
            lifts[(r.get("platform"), r.get("account"))].append(r["lift"])
    for r in rows:
        parts = []
        if r["R_per_1k"] is not None:
            parts.append(pct(Rs, r["R_per_1k"]))
        if r["lift"] is not None:
            parts.append(pct(lifts[(r.get("platform"), r.get("account"))], r["lift"]))
        r["engagement_score"] = round(sum(parts) / len(parts), 1) if parts else None
    return rows


def shortlist(rows, cfg):
    sc = cfg["shortlist"]
    ok = [r for r in rows if r.get("media") in sc["media"] and not r.get("is_repost") and r["relevant"]
          and (r["age_days"] is None or r["age_days"] >= cfg["min_age_days"]) and r["basis"] >= sc["min_basis"]
          and (r.get("video_url") or r.get("url"))]
    key = lambda r: (-(r["lift"] if r["lift"] is not None else 0), -(r["engagement_score"] or 0), -r["basis"])
    out, by_src = [], defaultdict(list)
    for r in ok:
        by_src[r.get("source")].append(r)
    for src, rs in by_src.items():
        rs.sort(key=key)
        clean = [r for r in rs if not r["confound"]]
        conf = [r for r in rs if r["confound"]]
        n_conf = int(sc["per_source"] * sc["max_confound_share"])
        pick = clean[: sc["per_source"] - min(n_conf, len(conf))] + conf[:n_conf]
        out += sorted(pick, key=key)[: sc["per_source"]]
    out.sort(key=key)
    return [{"vid": f"v{i + 1:02d}", **{k: r.get(k) for k in COLS}} for i, r in enumerate(out)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("posts", nargs="+", help="posts.jsonl files")
    ap.add_argument("--out-dir", default="data")
    ap.add_argument("--config")
    ap.add_argument("--now", help="YYYY-MM-DD used for post age (default: today)")
    a = ap.parse_args()
    cfg = load_config(a.config)
    now = date.fromisoformat(a.now) if a.now else date.today()
    posts, seen = [], set()
    for f in a.posts:
        for line in open(f):
            if line.strip():
                p = json.loads(line)
                if p["id"] not in seen:
                    seen.add(p["id"])
                    posts.append(p)
    rows = build(posts, cfg, now)
    os.makedirs(a.out_dir, exist_ok=True)
    lib = os.path.join(a.out_dir, "library.csv")
    with open(lib, "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=COLS, extrasaction="ignore")
        wr.writeheader()
        wr.writerows(sorted(rows, key=lambda r: -(r["engagement_score"] or -1)))
    short = shortlist(rows, cfg)
    json.dump(short, open(os.path.join(a.out_dir, "shortlist.json"), "w"), ensure_ascii=False, indent=1)
    print(f"library: {len(rows)} posts -> {lib}")
    print(f"shortlist: {len(short)} -> {os.path.join(a.out_dir, 'shortlist.json')}")
    for s in short[:40]:
        first = (s.get("text") or "").strip().splitlines()[0][:60] if s.get("text") else ""
        print(f"{s['vid']} {str(s.get('source'))[:16]:16} {str(s.get('account'))[:22]:22} basis={s['basis']:<7} "
              f"lift={s['lift']} {'C' if s['confound'] else ' '} {first}")


if __name__ == "__main__":
    main()
