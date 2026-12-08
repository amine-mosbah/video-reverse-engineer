#!/usr/bin/env python3
"""Normalise scraped or exported posts into one schema: posts.jsonl (one JSON object per line).

Every later step (rank, reverse-engineer) reads only this schema, so any source works as long as it
can be mapped here. See references/schema.md for the fields.

  # Apify LinkedIn posts (company pages, people or search runs of the harvestapi actors)
  python3 normalize.py linkedin data/raw/run1.json --source "competitor page" --out data/posts.jsonl
  # follower counts from the company actor, merged by account slug
  python3 normalize.py linkedin data/raw/run1.json --source "competitor page" \
      --followers data/raw/companies.json --out data/posts.jsonl --append
  # YouTube: the cache folder written by yt_crawl.py (flat tab listings plus full metadata)
  python3 normalize.py youtube data/raw/youtube --out data/posts.jsonl --append
  # Bring your own CSV (an export from any tool); column names are mapped in references/byo-data.md
  python3 normalize.py csv my-export.csv --source "manual" --out data/posts.jsonl --append

Text is kept in full, line breaks included. Nothing is truncated.
"""
import argparse
import csv
import glob
import json
import os
import sys

FIELDS = ["id", "platform", "source", "account", "account_followers", "author", "author_type", "author_headline",
          "is_repost", "date", "url", "media", "video_url", "thumb_url", "duration_s", "width", "height",
          "likes", "comments", "shares", "views", "text", "query", "metadata"]


def blank():
    return {k: None for k in FIELDS}


def slug(url):
    return (url or "").split("?")[0].rstrip("/").split("/")[-1]


def num(v):
    if v in (None, ""):
        return None
    try:
        return int(float(str(v).replace(",", "")))
    except ValueError:
        return None


# ---------------- LinkedIn (harvestapi post shape) ----------------
def li_media(p):
    if p.get("postVideo"):
        return "video"
    if p.get("document"):
        return "doc"
    if p.get("postImages"):
        return "image"
    return "text"


def linkedin(path, source, followers):
    items = json.load(open(path))
    for p in items:
        if p.get("type") not in (None, "post"):
            continue
        a = p.get("author") or {}
        q = p.get("query") or {}
        e = p.get("engagement") or {}
        v = p.get("postVideo") or {}
        target = q.get("targetUrl")
        account = slug(target) if target else (a.get("universalName") or a.get("publicIdentifier") or a.get("name") or "")
        r = blank()
        r.update({
            "id": f"li:{p.get('id')}", "platform": "linkedin", "source": source, "account": account,
            "author": a.get("name"), "author_type": a.get("type"), "author_headline": a.get("info"),
            "is_repost": bool(p.get("repostedBy")),
            "date": ((p.get("postedAt") or {}).get("date") or "")[:10] or None,
            "url": p.get("linkedinUrl"), "media": li_media(p),
            "video_url": v.get("videoUrl"), "thumb_url": v.get("thumbnailUrl"),
            "likes": num(e.get("likes")), "comments": num(e.get("comments")), "shares": num(e.get("shares")),
            "text": p.get("content") or "", "query": q.get("search") or target, "metadata": "apify",
        })
        # followers only make sense for the account's own posts on its own page
        if not r["is_repost"] and account in followers:
            r["account_followers"] = followers[account]
        yield r


def follower_map(path):
    out = {}
    if not path:
        return out
    for c in json.load(open(path)):
        u = c.get("linkedinUrl") or c.get("url")
        if u and c.get("followerCount") is not None:
            out[slug(u)] = c["followerCount"]
    return out


# ---------------- YouTube (yt_crawl.py cache) ----------------
def youtube(root, source):
    full = {}
    for f in glob.glob(os.path.join(root, "videos", "*.json")):
        try:
            d = json.load(open(f))
        except json.JSONDecodeError:
            continue
        if d and d.get("id"):
            full[d["id"]] = d
    seen = set()

    def row(vid, flat, chan, kind, src):
        v = full.get(vid) or {}
        r = blank()
        w, h = v.get("width"), v.get("height")
        r.update({
            "id": f"yt:{vid}", "platform": "youtube", "source": src,
            "account": v.get("channel") or flat.get("channel") or chan.get("channel"),
            "account_followers": v.get("channel_follower_count") or chan.get("channel_follower_count"),
            "author": v.get("channel") or flat.get("channel") or chan.get("channel"), "author_type": "channel",
            "is_repost": False,
            "date": (lambda d: f"{d[:4]}-{d[4:6]}-{d[6:]}" if d else None)(v.get("upload_date")),
            "url": f"https://www.youtube.com/watch?v={vid}", "media": "short" if kind == "shorts" else "video",
            "duration_s": v.get("duration") or flat.get("duration"), "width": w, "height": h,
            "likes": v.get("like_count"), "comments": v.get("comment_count"),
            "views": v.get("view_count") if v else flat.get("view_count"),
            "text": ((v.get("title") or flat.get("title") or "") + ("\n\n" + v["description"] if v.get("description") else "")),
            "thumb_url": v.get("thumbnail") or None, "metadata": "full" if v else "flat",
        })
        return r

    for f in sorted(glob.glob(os.path.join(root, "tabs", "*.json"))):
        d = json.load(open(f))
        if not d:
            continue
        kind = "shorts" if f.endswith("_shorts.json") else "videos"
        pool = d.get("_pool") or "channel"
        for e in d.get("entries") or []:
            if e.get("id") and e["id"] not in seen:
                seen.add(e["id"])
                yield row(e["id"], e, d, kind, f"{source or pool}")
    for f in sorted(glob.glob(os.path.join(root, "search", "*.json"))):
        d = json.load(open(f))
        for e in (d or {}).get("entries") or []:
            if e.get("id") and e["id"] not in seen:
                seen.add(e["id"])
                yield row(e["id"], e, {}, "shorts" if "/shorts/" in (e.get("url") or "") else "videos",
                          source or "youtube search")


# ---------------- Bring your own CSV ----------------
ALIASES = {
    "url": ["url", "post_url", "link", "permalink"],
    "account": ["account", "company", "page", "channel", "handle"],
    "author": ["author", "poster", "name"],
    "date": ["date", "posted_at", "published", "created_at"],
    "media": ["media", "type", "format", "media_type"],
    "likes": ["likes", "reactions", "like_count"],
    "comments": ["comments", "comment_count"],
    "shares": ["shares", "reposts", "share_count"],
    "views": ["views", "impressions", "plays", "view_count"],
    "account_followers": ["followers", "account_followers", "subscribers"],
    "text": ["text", "caption", "content", "copy", "body"],
    "video_url": ["video_url", "video", "media_url"],
    "duration_s": ["duration_s", "duration", "length_s"],
    "platform": ["platform", "network"],
}


def byo_csv(path, source):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rd = csv.DictReader(f)
        cols = {c.lower().strip(): c for c in rd.fieldnames or []}
        pick = {k: next((cols[a] for a in al if a in cols), None) for k, al in ALIASES.items()}
        if not pick["url"]:
            sys.exit(f"{path}: needs a url column (one of {ALIASES['url']})")
        for i, rowin in enumerate(rd):
            r = blank()
            for k, c in pick.items():
                if c:
                    r[k] = rowin.get(c)
            for k in ("likes", "comments", "shares", "views", "account_followers"):
                r[k] = num(r[k])
            r["duration_s"] = float(r["duration_s"]) if r["duration_s"] not in (None, "") else None
            r["id"] = f"csv:{os.path.basename(path)}:{i}"
            r["platform"] = (r["platform"] or "other").lower()
            r["source"], r["is_repost"], r["metadata"] = source, False, "byo"
            r["media"] = (r["media"] or "video").lower()
            r["date"] = (r["date"] or "")[:10] or None
            yield r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", choices=["linkedin", "youtube", "csv"])
    ap.add_argument("path")
    ap.add_argument("--source", default=None, help="label for where these posts came from, e.g. 'competitor page'")
    ap.add_argument("--followers", help="LinkedIn company actor output, for follower counts")
    ap.add_argument("--out", required=True)
    ap.add_argument("--append", action="store_true")
    a = ap.parse_args()

    if a.kind == "linkedin":
        rows = linkedin(a.path, a.source or "linkedin", follower_map(a.followers))
    elif a.kind == "youtube":
        rows = youtube(a.path, a.source)
    else:
        rows = byo_csv(a.path, a.source or "manual")

    existing = set()
    if a.append and os.path.exists(a.out):
        existing = {json.loads(l)["id"] for l in open(a.out) if l.strip()}
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    n = 0
    with open(a.out, "a" if a.append else "w") as f:
        for r in rows:
            if r["id"] in existing:
                continue
            existing.add(r["id"])
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            n += 1
    print(f"{n} posts -> {a.out}")


if __name__ == "__main__":
    main()
