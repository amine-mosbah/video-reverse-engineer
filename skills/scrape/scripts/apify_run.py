#!/usr/bin/env python3
"""Run one Apify actor with a hard cost cap and save its dataset as JSON.

The token comes from the file named in APIFY_TOKEN_FILE, or from APIFY_TOKEN. It is never printed,
logged or written to disk. Without a token the script exits with code 3 and a short message, so a
pipeline can skip scraping cleanly and fall back to bring-your-own data.

Apify enforces the cap server side: the run is started with maxTotalChargeUsd, and the actor stops
charging when it reaches it. --max-usd is required; there is no default spend.

  APIFY_TOKEN_FILE=~/.secrets/apify python3 apify_run.py \
      --actor harvestapi~linkedin-company-posts --input input.json \
      --max-usd 0.50 --out data/raw/run1.json

  python3 apify_run.py --actor ... --input ... --max-usd 0.50 --out ... --dry-run   # no token, no call
  python3 apify_run.py --attach <runId> --out data/raw/run1.json                     # resume waiting
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.apify.com/v2"
NO_TOKEN = 3


def token():
    path = os.environ.get("APIFY_TOKEN_FILE")
    if path:
        with open(os.path.expanduser(path)) as f:
            return f.read().strip()
    return os.environ.get("APIFY_TOKEN", "").strip() or None


def call(method, path, tok, body=None, params=None):
    url = API + path + ("?" + urllib.parse.urlencode(params) if params else "")
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", f"Bearer {tok}")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:  # the body may echo the request, never the token
        sys.exit(f"Apify API error {e.code} on {method} {path}: {e.read()[:300].decode(errors='replace')}")


def estimate(inp, price_per_1k):
    """Rough upper bound from the usual cap fields an actor input carries."""
    for k in ("maxPosts", "maxItems", "maxResults", "limit", "resultsLimit"):
        if isinstance(inp.get(k), int):
            per = inp[k]
            n = max(1, len(inp.get("targetUrls") or inp.get("urls") or inp.get("searchQueries") or [1]))
            return per * n, per * n * price_per_1k / 1000
    return None, None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--actor", help="actor id, e.g. harvestapi~linkedin-company-posts")
    ap.add_argument("--input", help="JSON file with the actor input")
    ap.add_argument("--max-usd", type=float, help="hard cap for this run, in USD (required to start a run)")
    ap.add_argument("--price-per-1k", type=float, default=2.0, help="actor price per 1,000 items, for the estimate")
    ap.add_argument("--attach", help="wait for an existing run id instead of starting one")
    ap.add_argument("--out", required=True)
    ap.add_argument("--timeout", type=int, default=1800, help="seconds before the run is aborted")
    ap.add_argument("--dry-run", action="store_true", help="print the estimate and exit; no token needed")
    a = ap.parse_args()

    if not a.attach:
        if not (a.actor and a.input and a.max_usd):
            sys.exit("--actor, --input and --max-usd are required to start a run")
        inp = json.load(open(a.input))
        n, usd = estimate(inp, a.price_per_1k)
        est = f"about {n} items, about ${usd:.2f}" if n else "no item cap found in the input: set maxPosts or similar"
        print(f"{a.actor}: {est}; hard cap ${a.max_usd:.2f}", flush=True)
        if usd and usd > a.max_usd:
            print("note: the estimate is above the cap, so the run will stop early at the cap", flush=True)
        if a.dry_run:
            return

    tok = token()
    if not tok:
        print("No Apify token (set APIFY_TOKEN_FILE or APIFY_TOKEN). Skipping this run; "
              "use bring-your-own data instead (see references/byo-data.md).", file=sys.stderr)
        sys.exit(NO_TOKEN)

    if a.attach:
        run = {"id": a.attach}
        print(f"attached to run {a.attach}", flush=True)
    else:
        run = call("POST", f"/acts/{a.actor}/runs", tok, inp, {"maxTotalChargeUsd": a.max_usd})["data"]
        print(f"run {run['id']} started, cap ${a.max_usd:.2f}", flush=True)

    t0 = time.time()
    while True:
        run = call("GET", f"/actor-runs/{run['id']}", tok)["data"]
        if run["status"] not in ("READY", "RUNNING"):
            break
        if time.time() - t0 > a.timeout:
            call("POST", f"/actor-runs/{run['id']}/abort", tok)
            sys.exit("timeout: run aborted")
        time.sleep(10)

    items = call("GET", f"/datasets/{run['defaultDatasetId']}/items", tok, params={"format": "json", "clean": "true"})
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "w") as f:
        json.dump(items, f, ensure_ascii=False, indent=1)
    cost = run.get("usageTotalUsd")
    print(f"status {run['status']}, {len(items)} items, cost ${cost if cost is not None else '?'} -> {a.out}")


if __name__ == "__main__":
    main()
