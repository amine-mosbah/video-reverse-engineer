# Optional: rea-video for a deeper breakdown

[rea-video](https://github.com/JuneYaooo/rea-video) (Apache 2.0) breaks a video down shot by shot:
how each shot was likely made (live action, screen recording, code render, 3D, AI video), stems
(voice, music, effects), tempo and key, sound effect timings, caption and on-screen text timings
(OCR), cut rhythm, and a remake plan. It writes a `VIDEO.md` package, `breakdown.json`,
`report.html`, a storyboard and per-shot frames. It runs locally on CPU.

It is optional. `shots.py` plus your own frame review covers the essentials with ffmpeg alone.

## Install (pinned, from upstream)
```
skills/reverse-engineer/scripts/rea_video_setup.sh .deps/rea-video
export REA_VIDEO_MODELS=~/.cache/rea-video/models   # optional, where models are cached
```

## Run it the way that worked
Without a vision model API (free, local), the agent acts as the vision model in a review step:
```
R=.deps/rea-video/bin/rea-video
$R survey ref.mp4 -o work/ref --lang en          # answers the cut questions it prints, re-run until done
$R decompose ref.mp4 -o work/ref --lang en --ocr-lang en
$R review work/ref                               # writes review_tasks.json and review_answers.json
#   look at storyboard.jpg and each shot sheet, fill review_answers.json (label probabilities, evidence)
$R apply-review work/ref --by <your-name> --lang en
$R summary work/ref/breakdown.json
```
With a vision model you can add `--vlm` (Gemini via `GEMINI_API_KEY`, or any OpenAI-compatible endpoint via `REA_VLM_BASE_URL`, `REA_VLM_API_KEY`, `REA_VLM_MODEL`). That is a paid API; keep it off unless you choose it.

## What to trust
- **The agent review is not optional.** On a clean motion graphics film, the pixel-only pass called almost half the duration "3D"; after a frame-by-frame review it was 0% 3D. Smooth vector gradients look like rendered surfaces to its features. Always check its labels against the frames.
- Measured values (cut times, tempo, loudness, stem levels, OCR text timings) are reliable. Inferences (stock or original music, TTS or human voice) are leanings with probabilities; report them as such.
- Its remake routes target generative video tools. For code-rendered shots, rebuild in HyperFrames with the `build-video` skill; use its rhythm and key frames (`video/rhythm.md`) for timing.

## Map it into our sheet
Copy into `BREAKDOWN.md`: the production mix, the shot table (time, seen, made), tempo and key, voice pace, sound effect count, caption timings, and the narrative roles. Keep `breakdown.json` beside it for reference; do not commit the source video, stems or frames of someone else's film.
