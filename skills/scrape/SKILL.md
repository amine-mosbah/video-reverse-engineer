---
name: scrape
description: Collect competitor and inspiration social posts (LinkedIn via Apify with a hard cost cap, public YouTube via yt-dlp, or your own CSV export) and normalise them into one posts.jsonl schema, then download shortlisted videos for local analysis. Use when someone wants to gather competitor videos or posts, set up Apify scraping runs, crawl YouTube channels, import an analytics export, or download reference videos.
---

# Scrape

Gets posts into `data/posts.jsonl` (schema: `references/schema.md`). Three routes, any mix:

| Route | Needs | Command |
|---|---|---|
| Apify (LinkedIn pages, people, video search) | your `APIFY_TOKEN` or `APIFY_TOKEN_FILE` | `scripts/apify_run.py` then `scripts/normalize.py linkedin` |
| YouTube (public channels, searches) | `yt-dlp` | `scripts/yt_crawl.py` then `scripts/normalize.py youtube` |
| Bring your own data | a CSV or JSON export | `scripts/normalize.py csv` |

## Steps

1. **Plan the runs before spending.** Write the accounts and searches into actor inputs (examples in `assets/apify-inputs/`). For each run print the estimate: `python3 scripts/apify_run.py --actor <id> --input <file> --max-usd <cap> --out <file> --dry-run`. Show the user the total and get a yes. Method and prices: `references/apify.md`.
2. **Smoke test** one run with 2 accounts x 10 posts and a $0.10 cap. Check that video URLs, dates and counts come through.
3. **Run** each actor with `--max-usd`. The cap is enforced by Apify (`maxTotalChargeUsd`). With no token the script exits with code 3 and you switch to bring-your-own data.
4. **Follower counts** (for rate per 1,000 followers): one run of the company actor, then `--followers` in `normalize.py`.
5. **Normalise** every raw file into one `posts.jsonl` (`--append`). Text is kept in full with line breaks.
6. **Rank** with the `rank` skill. It writes `data/shortlist.json`.
7. **Download** the shortlist the same day (signed URLs expire): `python3 scripts/download.py data/shortlist.json --out data/videos`. Delete with `--purge` after the analysis.

YouTube: `python3 scripts/yt_crawl.py --config assets/apify-inputs/youtube-channels.json --out data/raw/youtube`; when YouTube starts refusing, `scripts/yt_fetch_slow.py`.

## Rules
- Only public posts. No logged-in scraping, no cookies, no personal accounts.
- Never print or store the token. Use `APIFY_TOKEN_FILE` pointing at a file outside the repo.
- Downloaded videos stay on your machine for analysis and are deleted afterwards. Never re-upload them.
- Keep `data/` out of git (the repo's `.gitignore` already does).

## Outputs
- `data/raw/*.json`: raw actor datasets (git ignored).
- `data/posts.jsonl`: normalised posts.
- `data/videos/<vid>.mp4`: local copies of shortlisted videos (temporary).
