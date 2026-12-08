---
name: reverse-engineer
description: Reverse engineer reference videos (competitor or inspiration posts) into a written breakdown of how they were made: contact sheets, cut detection and shot list, type, motion, music, voice, sound effects, structure, packaging and a craft score, with optional deep analysis through rea-video. Use when someone wants to understand how a video was made, analyse a competitor video, make contact sheets or storyboards, or prepare a reference before writing a new script.
---

# Reverse engineer

**Input:** a local video file (from the `scrape` skill's `download.py`, or your own file).
**Output:** `work/<id>/BREAKDOWN.md` (the filled sheet), `breakdown.json`, contact sheets, a storyboard.

```
scripts/contact_sheet.sh data/videos/v03.mp4 work/v03            # whole film + first 2 s + frame at 1 s
python3 scripts/shots.py data/videos/v03.mp4 work/v03             # cuts, shots, loudness, BREAKDOWN.md skeleton
scripts/mosaic.sh ids.txt data/thumbs work/screen                 # screen many candidates at once
python3 -I scripts/faces.py data/videos work/faces.json           # optional, needs opencv
```

## Steps
1. Make the contact sheet and run `shots.py`. Read the sheet, the first-2-seconds strip and the storyboard with your image reading tool.
2. Optional deep pass with rea-video (`references/rea-video.md`). Review its shot labels against the frames; its pixel-only guesses are often wrong on motion graphics.
3. Fill `BREAKDOWN.md` section by section, following `references/method.md`: how it was made, type and look, sound, script and structure, packaging, score with evidence, what to adopt, what not to copy, how we would build ours.
4. Write the pattern in one line. That line, plus the adopt list, is what the `script` skill uses.
5. When the analysis is done, delete the downloaded source video (`scrape/scripts/download.py --purge data/videos`). Keep your notes.

## Rules
- Study formats; never copy assets, wording, music, characters or a brand's look one to one.
- If the reference stages a real brand (a real login page, a real logo), your version uses a fictional one.
- Frames, stems and transcripts of someone else's film stay local (`work/` and `data/` are git ignored).
- Every score has evidence: a timestamp, a frame or a quote.
