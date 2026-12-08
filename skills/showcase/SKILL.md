---
name: showcase
description: Build a self-contained showcase web page (one folder, works offline) for finished videos and image posts from a JSON manifest, with posters, a viewer, the post caption with a copy button, QA verdicts and download buttons, branded from brand.json. Use when asked to present, hand over, review or share a batch of finished videos and posts.
---

# Showcase

**Input:** `manifest.json` listing the items (video or image, file, title, caption, notes, optional QA file).
**Output:** `<out>/index.html` plus `<out>/media/` (copies of every file, video posters, the brand font and logo). Optional `<out>.zip`.

```bash
python3 skills/showcase/scripts/build_showcase.py showcase/manifest.json            # -> showcase/site/
python3 skills/showcase/scripts/build_showcase.py showcase/manifest.json --zip      # also showcase/site.zip
open showcase/site/index.html
```
A starting manifest is in `assets/manifest.example.json`; the docstring of `build_showcase.py` lists every field.

- Missing files become "Not rendered yet" cards; `--strict` fails instead (use it before a handover).
- `poster_t` picks the poster frame of a video (default: 40% in). Pick a frame that reads as a thumbnail.
- A `qa` path to a `qa.json` from the `qa` skill shows its verdict on the card.
- The page loads nothing from the internet, so it can be zipped and sent, or put on any static host. It is not published anywhere by this skill.
