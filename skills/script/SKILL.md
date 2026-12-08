---
name: script
description: Turn a reverse-engineered reference video into a new, original script for your brand: modelled-on line, look, a timed beat table (voiceover or on-screen text plus what is on screen), sound plan, claims used and fictional names, ready for the build-video skill. Use when someone wants to write a video script, adapt a competitor's format, plan a series of short social videos, or brief a builder.
---

# Script

**Input:** one or more `BREAKDOWN.md` files (from `reverse-engineer`), your `brand.json`, your approved claims list.
**Output:** `productions/<series>-SCRIPTS.md`, one section per video, in the format of `templates/script.md`, plus an optional build brief from `templates/build-brief.md`.

## Steps
1. Read the reference's "pattern in one line", the adopt list and the do-not-copy list.
2. Pick the one idea the video will carry. One idea per video.
3. Decide sound: **music only** (works muted on autoplay; the type carries the message) or **narrated** (a voiceover at 1.7 to 2.2 words per second, captions burned in for every spoken line). About half of a series can be music only.
4. Fill `templates/script.md`: the modelled-on line, the look in your palette, the beat table, the sound plan, the claims used, the fictional names.
5. Check the script against `brand.json` rules before anyone builds: banned characters and phrases, claims, fictional-only names, numbers either sourced or tagged as sample data.
6. For a builder (a person or an agent), add the series rules and quality bar from `templates/build-brief.md`.

Method and examples: `references/writing.md`.

## Rules
- Copy the format, never the content. Your own wording, look, characters, music.
- Hook in the first 2 seconds, readable muted, on screen from frame 0 or very early.
- Something changes every 2 to 4 seconds.
- Fictional companies, people, emails and domains in every staged scene (use reserved domains such as `.example`).
- Every number is sourced in the caption or tagged "Sample data" on screen.
