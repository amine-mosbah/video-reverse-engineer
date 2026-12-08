---
name: rank
description: Rank scraped social posts by performance relative to each account's own baseline (lift against the account median, rate per 1,000 followers, an engagement percentile score), flag posts whose engagement comes from outside the content, and write library.csv plus a shortlist of videos worth reverse engineering. Use after scraping, or when someone asks which competitor videos or posts performed best.
---

# Rank

**Input:** one or more `posts.jsonl` files (schema in the `scrape` skill, `references/schema.md`).
**Output:** `data/library.csv` (every post, full caption text) and `data/shortlist.json` (videos to study, ids `v01`...).

```
python3 scripts/build_library.py data/posts.jsonl --out-dir data [--config assets/rank-config.example.json] [--now YYYY-MM-DD]
```

## Why lift, not raw counts
Platforms hide views from scrapers on most post types, and accounts differ hugely in size, paid boosting and posting volume. A post that gets 4x what its own account usually gets tells you more about the content than a big account's average post. So:
- `E = likes + 2 x comments + 3 x shares` (comments and shares cost the viewer more and carry the post further);
- `basis` is views where the platform gives them (YouTube), else `E`;
- `lift = basis / median basis of that account's own posts` (at least 5 posts, reposts excluded);
- `R_per_1k = E / followers x 1000` when followers are known;
- `engagement_score` = mean of the percentile on R (whole library) and on lift (within the account), 0 to 100.

Details, the craft rubric and the evaluator protocol: `references/rubric.md`.

## Steps
1. Run the script. Read the printed top of the shortlist.
2. Look at `confound` posts (hiring, funding, awards, events, rebrands, analyst reports). They are capped in the shortlist because their engagement says little about how to make a video. Tune `confound_regex` in a config file for your market.
3. For keyword search runs, set `relevant_regex` and `relevant_sources` so off-topic hits drop out.
4. Skim the shortlist thumbnails or contact sheets (the `reverse-engineer` skill makes them) and drop anything that is not really a video format you could make. Score the rest with the craft rubric (Part C), so the final library score is half engagement, half craft.
5. Hand the top 5 to 10 to `reverse-engineer`.

## Rules
- Posts younger than `min_age_days` (7) are kept in the library but left out of the shortlist; they are still collecting.
- A repost is credited to its original author and never counts toward the reposting account's baseline.
- Report disagreements between engagement and craft rather than hiding them in the average.
