# Data between the steps

```
                 Apify actors  ─┐
your CSV export (bring your own)├─> scrape/normalize.py ─> data/posts.jsonl
     yt-dlp (public YouTube)   ─┘                             │
                                                              v
                                         rank/build_library.py ─> data/library.csv
                                                              └─> data/shortlist.json (v01, v02, ...)
                                                                        │
                                               scrape/download.py <─────┘ ─> data/videos/v01.mp4
                                                                        │
             reverse-engineer: contact_sheet.sh, shots.py, (rea-video) ─> work/v01/BREAKDOWN.md, breakdown.json
                                                                        │
                                  script: templates/script.md ──────────> productions/<series>-SCRIPTS.md, build brief
                                                                        │
     build-video: new_production.py, run.py (voice, cues, build, music, sfx, mix, render)
                                                                        │──> productions/<slug>/renders/<slug>.mp4
                                         qa: qa.py (+ asr, upstream) ──>│    productions/<slug>/qa/QA.md
                                image-posts: shot.mjs ─────────────────>│    posts/<slug>/out/post.png
                                                                        v
                                    showcase: build_showcase.py ──> showcase/site/index.html (+ .zip)
```

## Files you keep in git
`brands/`, `productions/<slug>/` (sources only: `production.json`, `cues.py`, `template.html`, `music/`, `NOTES.md`), `posts/<slug>/` (HTML and `post.json`), `showcase/manifest.json`.

## Files git ignores
`data/`, `work/`, every render, audio file, QA output and showcase build. They are either other people's content or regenerated from sources.

## Schemas
- `posts.jsonl`: `skills/scrape/references/schema.md`.
- `library.csv`, `shortlist.json`: `skills/rank/SKILL.md`.
- `breakdown.json` (`vre.breakdown.v1`): `skills/reverse-engineer/references/method.md`.
- `production.json`, `cues.json`: `skills/build-video/references/pipeline.md`.
- `post.json`: `skills/image-posts/scripts/shot.mjs` header.
- showcase manifest: `skills/showcase/scripts/build_showcase.py` header.
