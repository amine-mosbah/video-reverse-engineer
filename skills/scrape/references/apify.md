# Apify: actors, costs and caps

You need your own Apify account and API token (Console > Settings > API & Integrations). Put the
token in a file outside the repo and export `APIFY_TOKEN_FILE=/path/to/that/file`, or export
`APIFY_TOKEN` for the session. The scripts never print it.

## Actors that worked well for LinkedIn (no cookie, no logged-in account)

| Actor | Use | Price seen (recheck on the Apify store) |
|---|---|---|
| `harvestapi~linkedin-company-posts` | Company page posts with media URLs and counts; date filter | about $2 per 1,000 posts |
| `harvestapi~linkedin-profile-posts` | Posts by people (founders, employees) | about $2 per 1,000 posts |
| `harvestapi~linkedin-post-search` | Discovery: keyword search with `contentType: videos` | about $2 per 1,000 posts |
| `harvestapi~linkedin-company` | Follower counts | about $4 per 1,000 companies |

Prices change. Read the actor page before a run and pass `--price-per-1k` so the estimate is right.
Other platforms (Instagram, TikTok, X) have actors too; write an input file, run it with the same
script, then add a small mapping in `normalize.py` or export to CSV.

## Planning a scrape

| Run | What | Typical cap |
|---|---|---|
| 0 | Smoke test: 2 accounts x 10 posts | $0.10 |
| 1 | Competitor pages, 10 to 20 pages x up to 150 posts, 12 months | $3 to $6 |
| 2 | People at those companies, about 15 x 100 posts | about $3 |
| 3 | Video search, about 10 queries x 200 posts, 6 months | about $4 |
| 4 | Out of industry brands with strong video, about 20 accounts x 100 | about $4 |
| 5 | Follower counts for every account | under $0.50 |

A full first pass usually lands between $15 and $25. Set a total budget, print every estimate with
`--dry-run`, and stop to ask before any run that would push the total past it.

## Choosing accounts
- Direct competitors, plus the people who post for them (founders, marketing leads). Pick the people from the data: the employees each page reposts most, and authors who get engagement in the search runs.
- Out-of-industry brands known for video craft in the same buyer world. Their formats often transfer better than competitors' do.
- Your own page as a baseline.

## Caveats
- Platforms show reactions, comments and reposts to scrapers, not views or impressions. That is why ranking uses lift against the account's own median.
- Follower counts are taken on the scrape date, not the post date.
- Video URLs are signed and expire. Download shortlisted videos the same day.
