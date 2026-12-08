---
name: qa
description: Check a rendered social video before it ships: technical gates (codec, size, frame rate, duration, audio and video length, loudness at -14 LUFS, true peak, near-empty frames), on-screen copy against the brand rules, placeholder voice lines, an optional speech recognition check that every line and the brand name are heard, an optional upstream verify pass, plus a 1 fps contact sheet and stills for a human review round. Use after rendering a video, before showing it to anyone, or when asked to review or QA a video.
---

# QA

**Input:** an MP4 and, ideally, its production folder (for `cues.json`, `production.json` and the brand).
**Output:** `<production>/qa/QA.md` and `qa.json` (gate table and verdict), a 1 fps contact sheet, first and last frames, stills at named beats. Exit code 1 when a gate fails.

```
python3 scripts/qa.py renders/<slug>.mp4 --production productions/<slug>
python3 scripts/qa.py renders/<slug>.mp4 --production productions/<slug> --asr        # narrated: speech check
scripts/verify_upstream_setup.sh .deps/motion-video-skill && export MOTION_VIDEO_SKILL_DIR=$PWD/.deps/motion-video-skill
python3 scripts/qa.py renders/<slug>.mp4 --production productions/<slug> --upstream   # adds motion-video-skill verify.sh
```
HyperFrames' own checks are worth running too, from the production's `film/` folder: `hf.sh check --json` (layout: clipped or overlapping text, contrast, text below a size floor) and `hf.sh snapshot --at 0,1.5,...` (stills before a full render).

## A review round
1. Run `qa.py`. Fix every FAIL.
2. Look at the contact sheet, the first frame (is it a thumbnail?), the last frame, and a still at every beat change. Compare them with the reference's contact sheet.
3. Go through `references/checklist.md` and write what you find, with timestamps, in `qa/r<N>/NOTES.md`.
4. Fix, re-render, repeat. At least two rounds. Keep each round's evidence in `qa/r1`, `qa/r2`.
5. Last gate: a person watches and listens with sound on, then with sound off. Automatic checks are not listening.

## What the gates mean
| Gate | Why |
|---|---|
| container, size/fps, cfr | Platforms re-encode anything odd; a variable frame rate drifts captions |
| duration, av-length | The mix and the picture must end together |
| loudness, true-peak | Feeds normalise to about -14 LUFS; a louder master gets turned down, a clipped one distorts |
| flat | An empty frame between scenes reads as a glitch on a phone (edge density, 10 fps sampling, 0.3 s) |
| copy | Banned characters and phrases slip in through UI labels and URLs, not just headlines |
| voice | Placeholder (silent) voice lines must never ship |
| asr | A mispronounced brand name or a dropped word only shows up when you listen |
