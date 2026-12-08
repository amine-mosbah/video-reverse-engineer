---
name: build-video
description: Build a branded social video (1080x1350, 30 fps) from code with HyperFrames, GSAP and three.js, with an original coded music score, optional ElevenLabs voiceover and sound effects, a loudness-correct mix and a rendered MP4. Starts from a template (music-only or narrated) and a brand.json, so nothing is hardcoded. Use when asked to make, build, render or re-time a short product video, an explainer, or a film modelled on a reverse-engineered reference.
---

# Build video

**Inputs:** a brand (`brand.json` with colours, fonts, logo, voice, rules), a script (see the `script` skill) and a template.
**Output:** `<production>/renders/<slug>.mp4`, the built `film/` folder, `music.wav` and `mix.wav`, and (with the `qa` skill next to this one) `qa/QA.md`.

## Setup (once)
```bash
cd skills/build-video && npm ci                 # gsap, three, puppeteer-core (pinned)
npx @puppeteer/browsers@3.3.1 install chrome-headless-shell@152.0.7977.54 --path ~/.cache/puppeteer
```
HyperFrames runs through `scripts/hf.sh` (npx, pinned to 0.10.10, telemetry off). Needs Node 22.19+, Python 3.10+, ffmpeg.

## Make a production
```bash
python3 scripts/new_production.py my-film --template music-only --brand brands/acme/brand.json --title "My film"
# edit productions/my-film/: cues.py (timing, copy), template.html (scenes), music/arrangement.js (score)
python3 scripts/run.py productions/my-film                     # voice, cues, build, music, sfx, mix, render, qa
python3 scripts/run.py productions/my-film --from build        # after a template edit
python3 scripts/run.py productions/my-film --steps cues,build  # then preview stills:
(cd productions/my-film/film && ../../../skills/build-video/scripts/hf.sh snapshot --at 1,4,8 --no-end -o ../qa/snap)
```

## Templates
| Template | Clock | Keys |
|---|---|---|
| `music-only` | a BPM grid in `cues.py`; every beat on a beat | none |
| `narrated` | the voice: line lengths and word timings set every cue | ElevenLabs (placeholders without, and QA fails the voice gate) |

Each template has a `NOTES.md` on what to change first.

## Rules that keep renders deterministic
- The page registers one paused GSAP timeline as `window.__timelines["main"]`. No `requestAnimationFrame`, timers, `Date` or unseeded random.
- three.js draws only in the `hf-seek` listener, from `e.detail.time`.
- Every visual hit sits on a cue from `cues.json`, and the score reads the same cues, so picture and sound cannot drift.
- Copy comes from `cues.json`; `build.py` fails on any leftover `__PLACEHOLDER__`.

## References
- `references/pipeline.md`: what each step reads and writes, the production folder, budgets.
- `references/hyperframes.md`: the composition contract, the 3D logo, layout checks, common failures.
- `references/music-arrangement.md`: writing a score with `score-kit.js`.
- `references/voice-and-sfx.md`: ElevenLabs voice and effects, caching, costs, no-key behaviour.
