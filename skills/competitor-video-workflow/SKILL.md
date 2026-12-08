---
name: competitor-video-workflow
description: End-to-end workflow for studying what works in a market's social videos and making original branded videos and image posts from those lessons. Collect posts (Apify, your own export, or yt-dlp), rank them by lift over each account's own baseline, reverse engineer the winners shot by shot, write new scripts for your brand, build the videos in code with an original score, QA them, make image posts, and hand everything over on a showcase page. Use when asked to analyse competitor or category videos, find what performs, or run the whole research to production pipeline.
---

# Competitor video workflow

This skill is the map; each step is its own skill with its own inputs and outputs, so you can start anywhere.

```
scrape ──> rank ──> reverse-engineer ──> script ──> build-video ──> qa ──> showcase
                                                 └─> image-posts ───────┘
```

| Step | Skill | In | Out |
|---|---|---|---|
| 1 Collect | `scrape` | account list, or your own CSV, or YouTube URLs | `data/posts.jsonl`, downloaded media (local only) |
| 2 Rank | `rank` | `posts.jsonl` | `library.csv`, `shortlist.json` (lift over each account's median) |
| 3 Study | `reverse-engineer` | a shortlisted video | `breakdown.json`, `BREAKDOWN.md`, contact sheets |
| 4 Write | `script` | breakdowns, your brand | `SCRIPT.md` per video, a build brief |
| 5 Build | `build-video` | script, `brand.json`, a template | `renders/<slug>.mp4` |
| 6 Check | `qa` | the MP4 and its production | `qa/QA.md`, contact sheet, PASS or FAIL |
| 7 Stills | `image-posts` | copy, `brand.json` | PNG posts |
| 8 Hand over | `showcase` | a manifest | an offline page with every item |

## Before you start
- Set up the brand: copy `brands/acme/` to `brands/<yours>/`, edit `brand.json`, add your logo SVGs and fonts (see the root README).
- Keys: Apify (`APIFY_TOKEN`) only for step 1 with Apify, ElevenLabs only for voiceover and generated effects. Everything else runs without keys. Paid steps have caps and a dry run.
- Read `references/ethics.md`. Study formats; never reuse anyone's footage, music, logo, copy or people.

## Running it with an agent
Work in this order and stop for a human at the marked points:
1. Scrape a small sample first (`--dry-run` shows the cost cap). Normalise, rank, read the shortlist. **Check with the human** which references to study.
2. Reverse engineer 3 to 5 references. Write what each one does in the first 2 seconds, its beat structure and its packaging.
3. Write scripts that borrow structure, never content. **Check the scripts with the human** before building.
4. Build, QA, fix, re-render. At least two QA rounds per video. **A human watches with sound on** before anything ships.
5. Build the showcase and hand over. Posting is a human's job.

More: `references/pipeline.md` (data that flows between steps, folder layout), `references/ethics.md`.
