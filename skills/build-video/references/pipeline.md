# Pipeline

`run.py <production>` runs these steps in order. Each step is a separate script, so you can run, re-run or replace any one of them.

| Step | Script | Reads | Writes |
|---|---|---|---|
| voice | `voice.py` | `production.json` voice lines, brand `voice` | `audio/<id>.mp3` + `.json` (alignment), `audio/lines.json` |
| cues | the production's `cues.py` | `production.json`, `audio/lines.json` (narrated) | `cues.json` |
| build | `build.py` | `template.html`, `cues.json`, `brand.json`, `assets/` | `film/index.html`, `film/assets/` (js, fonts, brand logos) |
| music | `render_music.mjs` | `cues.json`, `music/arrangement.js`, `templates/score-kit.js` | `film/assets/music.wav` |
| sfx | `sfx.py` | `production.json` `sfx` prompts | `sfx/<id>.mp3` (cached) |
| mix | `mix.py` | `music.wav`, voice lines, `sfx/`, `cues.json` | `film/assets/mix.wav` at the brand loudness |
| render | `hf.sh render` (HyperFrames) | `film/` | `renders/<slug>.mp4` |
| qa | `../qa/scripts/qa.py` | the MP4, the production | `qa/QA.md`, `qa.json`, contact sheet, stills |

## The production folder
```
productions/<slug>/
  production.json     slug, title, template, brand path, music seed, budgets, voice lines, sfx prompts
  cues.py             the clock: beats or voice timings, copy, the sound effect sheet -> cues.json
  template.html       the film (one HTML page, GSAP timeline, three.js end card)
  music/arrangement.js  the score
  assets/             optional images or icons copied into film/assets/
  NOTES.md            what changed and why, the last verified result
  film/ audio/ sfx/ renders/ qa/   generated, git-ignored
```

## cues.json
Everything that has a time lives here, and both the page and the score read it:
```json
{ "cues":  { "duration": 16.75, "beat": 0.5, "open": 3.5, "turn": 6.0,
             "hook1": "Your week fills up", "endLine": "...", "meetings": [ ... ] },
  "clips": { "__C_main__": 0 },
  "voice": [{ "id": "N1", "t": 0.6 }],
  "sfx":   [{ "id": "whoosh", "t": 9.6, "db": -8 }] }
```
`build.py` puts the `cues` object into the page in place of `__CUES__` (the template reads it as `const C = __CUES__;`) and fills any placeholder named in `clips`. It fails if a `__PLACEHOLDER__` is left. The score receives the same `cues` object as `C`.

## Budgets
- `budget.tts_chars`: `voice.py` stops before a run that would bill more characters. Cached lines cost nothing.
- `budget.new_sfx`: `sfx.py` generates at most this many new effects per run.
- Neither script calls anything without a key.

## Re-running
- After a copy or timing change: `--from cues`.
- After a template change only: `--from build` (music and mix are fast, they re-run too).
- After a score change: `--from music`.
