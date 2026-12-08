# video-reverse-engineer

Study what works in your market's social videos, then make your own: original, branded, built in code, checked before anyone sees them.

This repository is a set of **agent skills** (for Claude Code and other agents that read `SKILL.md` files) and the plain scripts behind them. Together they cover the whole loop:

1. Collect posts from competitors and inspiration accounts.
2. Rank them by how much better each did than its own account usually does.
3. Reverse engineer the winners shot by shot.
4. Write new scripts that borrow the format, never the content.
5. Build the videos in HTML, GSAP and three.js, with an original coded music score.
6. QA them against hard gates, and make matching image posts.
7. Hand everything over on an offline showcase page.

![Demo outputs: three frames of the Acme film and the Acme image post](docs/media/demo-strip.jpg)

*The demo outputs, made with no API keys: frames from `acme-week` (a 16.8 s music-only product film for a fictional brand) and the `acme-focus` image post.*

**Who it is for:** marketers, founders and video makers who post short product videos (LinkedIn, YouTube Shorts, Instagram and similar), and who want a repeatable, evidence-based way to make them. It also suits developers who want a video pipeline that an agent can run end to end.

---

## Contents
- [API keys you need](#api-keys-you-need)
- [How it fits together](#how-it-fits-together)
- [The skills](#the-skills)
- [Installation](#installation)
- [Quickstart: the Acme demo](#quickstart-the-acme-demo)
- [Set up your own brand](#set-up-your-own-brand)
- [Walkthrough: from competitors to a finished video](#walkthrough-from-competitors-to-a-finished-video)
- [Configuration and environment variables](#configuration-and-environment-variables)
- [Folder layout and data schemas](#folder-layout-and-data-schemas)
- [Costs](#costs)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)
- [FAQ](#faq)
- [Ethics and legal notes](#ethics-and-legal-notes)
- [Licence and credits](#licence-and-credits)

---

## API keys you need

Two steps call paid services. **You need your own accounts and keys for them.** Nothing in this repository includes or shares keys.

| Key | Needed for | Where to get it | Environment variable |
|---|---|---|---|
| **Apify API token** | Scraping social posts with Apify (the `scrape` skill, `apify_run.py`) | Create an account at [apify.com](https://apify.com), then go to Console > Settings > API & Integrations and copy your **Personal API token** | `APIFY_TOKEN`, or `APIFY_TOKEN_FILE` (path to a file holding it) |
| **ElevenLabs API key** | Voiceover (text to speech) and generated sound effects (the `build-video` skill, `voice.py` and `sfx.py`) | Create an account at [elevenlabs.io](https://elevenlabs.io), then go to your profile > API Keys and create a key. Give it access to Text to Speech and Sound Effects | `ELEVENLABS_API_KEY`, or `ELEVENLABS_KEY_FILE` (path to a file holding it) |

**Where to put a key.** The safest way is a file outside the repository that only you can read. Then point an environment variable at that file:
```bash
mkdir -p ~/.config/vre && chmod 700 ~/.config/vre
printf '%s' 'paste-your-token-here' > ~/.config/vre/apify.key        # do this in your editor if you prefer
printf '%s' 'paste-your-key-here'   > ~/.config/vre/elevenlabs.key
chmod 600 ~/.config/vre/*.key
export APIFY_TOKEN_FILE=~/.config/vre/apify.key
export ELEVENLABS_KEY_FILE=~/.config/vre/elevenlabs.key
```
Or export the plain variables (`APIFY_TOKEN=...`, `ELEVENLABS_API_KEY=...`) for one shell session. `.env.example` lists every variable. If you copy it to `.env`, git ignores that file; load it yourself (for example `set -a; . ./.env; set +a`), because the scripts read only the environment.

**Keys are never committed.** `.gitignore` excludes `.env`, `*.key` and `secrets/`. The scripts read a key only when they need it, send it only to that service, and never print it or write it to disk.

**Costs and caps** (prices change, so check the provider's current pricing; details in [Costs](#costs)):
- **Apify.** `apify_run.py` requires `--max-usd`, and Apify enforces it as a hard limit (`maxTotalChargeUsd`). `--dry-run` prints an estimate without a token and without a call. A typical first research pass costs about $15 to $25. A smoke test costs about $0.10.
- **ElevenLabs.**
  - `voice.py` stops before any run that would bill more than `budget.tts_chars` characters.
  - `sfx.py` makes at most `budget.new_sfx` new effects per run.
  - Both cache every result, so a re-run never bills the same line or effect twice.
  - A 30-second narrated film is about 400 to 600 characters per take.

**What works with no keys at all:**
- **Bring your own data.** Import a CSV export from any analytics or listening tool (`normalize.py csv`).
- **Public YouTube.** Crawl channels and searches, and download references, with yt-dlp.
- **Ranking and reverse engineering.** Contact sheets, cut detection, loudness, breakdowns, and rea-video (which runs locally).
- **Music-only videos.** These use an original coded score and synthesised UI sounds (clicks, typing, whooshes). The whole Acme demo is one.
- **Narrated videos in draft.** Without a key, `voice.py` writes silent placeholder lines with estimated timing, so you can time and preview the film. QA refuses to pass a film with placeholders.
- **Image posts, QA and the showcase.**

Without a key, the paid scripts exit cleanly with a message: `apify_run.py` exits with code 3, `voice.py` writes placeholders and `sfx.py` skips.

---

## How it fits together

```
 ┌──────────────── RESEARCH ────────────────┐   ┌──────────────── PRODUCTION ───────────────────┐

  Apify (token)  ┐
  your CSV       ├─ scrape ─> posts.jsonl ─ rank ─> library.csv     script ─> SCRIPTS.md + brief
  yt-dlp (free)  ┘                                  shortlist.json     ^             │
                                                         │             │             v
                                          scrape/download.py           │      build-video
                                                         v             │   voice > cues > build >
                                       reverse-engineer ─> BREAKDOWN.md┘   music > sfx > mix > render
                                       (contact sheets, shots, sound,            │
                                        packaging, optional rea-video)           v
                                                                          qa ─> QA.md, PASS/FAIL
                                                         brand.json             │
                                                 (colours, fonts, logo,         │   image-posts ─> PNG
                                                  voice, copy rules)            v        │
                                                                        showcase ─> index.html (+zip)
```

`brand.json` feeds every production step, so no colour, font, logo or rule is hardcoded in a template.

---

## The skills

Each skill lives in `skills/<name>/` with a `SKILL.md` (what an agent reads first), plus `scripts/`, `references/`, `templates/` and `assets/` as needed. Each one works on its own from files, so you can start at any step.

| Skill | What it does | Inputs | Outputs | Main commands |
|---|---|---|---|---|
| [`competitor-video-workflow`](skills/competitor-video-workflow/SKILL.md) | The map: runs the steps below in order, with human checkpoints | a goal, a brand | everything below | (orchestrates) |
| [`scrape`](skills/scrape/SKILL.md) | Collect posts from Apify (LinkedIn and others), YouTube (yt-dlp) or your own CSV; download shortlisted videos | account lists, actor inputs, CSV | `data/posts.jsonl`, `data/videos/*.mp4` | `apify_run.py`, `normalize.py`, `yt_crawl.py`, `download.py` |
| [`rank`](skills/rank/SKILL.md) | Score every post against its own account's median (lift), rate per 1,000 followers, and flag confounds (hiring, funding, awards) | `posts.jsonl` | `library.csv` (full captions), `shortlist.json` | `build_library.py` |
| [`reverse-engineer`](skills/reverse-engineer/SKILL.md) | Contact sheets, cut detection, a shot list, loudness and silences, and a written breakdown of look, sound, structure and packaging | a video file | `work/<id>/BREAKDOWN.md`, `breakdown.json`, sheets, storyboard | `contact_sheet.sh`, `shots.py`, `mosaic.sh`, `faces.py`, `rea_video_setup.sh` |
| [`script`](skills/script/SKILL.md) | Turn a breakdown into an original script: a beat table, look, sound plan, claims and fictional names | breakdowns, brand, claims | `productions/<series>-SCRIPTS.md`, build brief | templates `script.md`, `build-brief.md` |
| [`build-video`](skills/build-video/SKILL.md) | Build the film in HTML, GSAP and three.js (3D logo end card), with an original coded score, optional ElevenLabs voice and effects, a mix normalised to -14 LUFS, and a HyperFrames render | script, `brand.json`, a template | `productions/<slug>/renders/<slug>.mp4` | `new_production.py`, `run.py`, `hf.sh`, `logo_svg.py` |
| [`qa`](skills/qa/SKILL.md) | Hard gates (codec, size, frame rate, duration, A/V length, loudness, true peak, empty frames, copy rules, placeholder voice), plus optional speech recognition and upstream checks, a contact sheet and stills | an MP4 and its production | `qa/QA.md`, `qa.json`, exit code 1 on FAIL | `qa.py`, `asr_check.py`, `verify_upstream_setup.sh` |
| [`image-posts`](skills/image-posts/SKILL.md) | Still posts from HTML with brand tokens injected, a procedural 3D phone, and a copy check | copy, `brand.json` | `posts/<slug>/out/*.png` | `new_post.py`, `shot.mjs` |
| [`showcase`](skills/showcase/SKILL.md) | An offline page of finished videos and posts, with posters, a viewer, captions, QA verdicts and downloads | `manifest.json` | `showcase/site/index.html`, optional `.zip` | `build_showcase.py` |

Reference guides inside the skills:
- the reverse-engineering method: `skills/reverse-engineer/references/method.md`;
- the quality rubric: `skills/rank/references/rubric.md`;
- the QA checklist: `skills/qa/references/checklist.md`;
- writing the music: `skills/build-video/references/music-arrangement.md`;
- voice and sound effects: `skills/build-video/references/voice-and-sfx.md`;
- HyperFrames rules: `skills/build-video/references/hyperframes.md`;
- ethics: `skills/competitor-video-workflow/references/ethics.md`.

---

## Installation

### Requirements
| Tool | Version | Why | Install |
|---|---|---|---|
| Node.js | 22.19 or newer | HyperFrames, the music render, image posts | [nodejs.org](https://nodejs.org) or `brew install node` |
| Python | 3.10 or newer | every script (the core uses only the standard library) | [python.org](https://python.org) or your package manager |
| FFmpeg and ffprobe | any recent build (7 or newer tested up to 9) | audio, video, loudness, contact sheets | `brew install ffmpeg`, `apt install ffmpeg` |
| Chrome headless shell | 152.0.7977.54 (pinned) | renders pages and the music offline | `scripts/setup.sh` installs it into `~/.cache/puppeteer` |
| HyperFrames | 0.10.10 (pinned) | HTML to MP4 | runs through `npx`, nothing to install (`skills/build-video/scripts/hf.sh`) |
| yt-dlp | 2026.11.23 | YouTube crawling and downloads (optional) | `pip install -r requirements.txt` |
| rea-video | commit 601e82b | deep video analysis: stems, OCR, transcripts (optional) | `skills/reverse-engineer/scripts/rea_video_setup.sh` (needs [uv](https://docs.astral.sh/uv/)) |
| mlx-whisper or faster-whisper | 0.4.3 or 1.2.1 | the speech check in QA (optional) | `pip install -r requirements-optional.txt` |

### Steps
```bash
git clone https://github.com/amine-mosbah/video-reverse-engineer
cd video-reverse-engineer
scripts/setup.sh              # checks node, python and ffmpeg; npm ci in the skills; installs Chrome headless shell
scripts/setup.sh --python     # optional: also a .venv with yt-dlp and fontTools
```
`setup.sh` is safe to re-run. It installs nothing globally except the pinned Chrome build in `~/.cache/puppeteer`. If you already have Chrome, set `CHROME_PATH` instead.

Optional extras:
```bash
.venv/bin/pip install -r requirements-optional.txt                         # opencv (faces), whisper (speech check)
skills/reverse-engineer/scripts/rea_video_setup.sh                          # rea-video into .deps/rea-video
skills/qa/scripts/verify_upstream_setup.sh && export MOTION_VIDEO_SKILL_DIR=$PWD/.deps/motion-video-skill
```

### Install the skills into your agent
The skills follow the Agent Skills format (`skills/<name>/SKILL.md` with `name` and `description` front matter). Pick one of these:
```bash
# all projects: link into your user skills folder
mkdir -p ~/.claude/skills && for s in skills/*/; do ln -s "$PWD/$s" ~/.claude/skills/; done

# one project: copy into that project's .claude/skills
mkdir -p /path/to/project/.claude/skills && cp -R skills/* /path/to/project/.claude/skills/

# or with the skills CLI
npx skills add amine-mosbah/video-reverse-engineer
```
Symlinks keep the skills' `node_modules` working. If you copy them instead, run `npm ci` inside `build-video` and `image-posts` in the new location. The build-video `run.py` finds the `qa` skill next to it (`../qa`), so keep the skills together.

Then ask your agent, for example: *"Use the competitor-video-workflow skill. Here is my brand and a CSV of competitor posts; find the three formats that work best and make one music-only video."*

---

## Quickstart: the Acme demo

No keys and no network calls (after setup). This builds one film, one image post and the showcase page:
```bash
scripts/demo.sh
```
Which runs:
```bash
python3 skills/build-video/scripts/run.py productions/acme-week           # film + QA
node skills/image-posts/scripts/shot.mjs posts/acme-focus/post.json       # image post
python3 skills/showcase/scripts/build_showcase.py showcase/manifest.json --strict
```
Outputs (all git-ignored):
- `productions/acme-week/renders/acme-week.mp4`: 1080 x 1350, 30 fps, 16.77 s, H.264 and AAC, about 4.5 MB.
- `productions/acme-week/qa/QA.md`: the gate table, a 1 fps contact sheet, and the first and last frames.
- `posts/acme-focus/out/post.png`: a 1080 x 1350 post with a 3D phone.
- `showcase/site/index.html`: open it in a browser.

Last verified result on macOS (Apple silicon, Node 26, Python 3.14, FFmpeg 9.0.1):
- QA verdict PASS: -14.1 LUFS integrated, true peak -2.1 dBTP, no flat frames, copy clean, A/V lengths equal.
- The upstream motion-video-skill `verify.sh` gate also passes.
- The render takes about 6 s and the whole demo about 16 s.

---

## Set up your own brand

A brand is a folder with a `brand.json`, logo SVGs and font files. Start from Acme:
```bash
cp -R brands/acme brands/mybrand
```

### brand.json
```jsonc
{
  "name": "Acme",                       // used in copy checks and the speech check
  "url": "acme.example",                // shown on end cards and post footers
  "tagline": "...", "end_line": "...",  // end card line
  "colors": {                           // become CSS variables: --paper, --ink, --accent, --accent-soft, ...
    "paper": "#F6F4EF", "ink": "#0F1222", "muted": "#646A7C", "line": "#E5E2DA",
    "accent": "#FF5B2E", "accent_soft": "#FFE3D6", "glow": "#FFB38F",
    "deep": "#1E2A5A", "night": "#0B0E1C", "ok": "#1F9D63", "ok_soft": "#DDF3E7"
  },
  "fonts": {
    "display": { "family": "Geist", "file": "fonts/Geist.ttf", "weight": "100 900" },
    "body":    { "family": "Geist", "file": "fonts/Geist.ttf", "weight": "100 900" },
    "bold_file": "fonts/Geist-Bold.ttf", "license": "fonts/OFL.txt"
  },
  "logo": { "ink": "logo-ink.svg", "light": "logo-light.svg", "accent": "logo-accent.svg",
            "mark_ink": "mark-ink.svg", "mark_light": "mark-light.svg" },
  "logo3d": { "svg": "logo-ink.svg", "face": "#0F1222", "face_dark": "#FFFFFF", "side": "#FF5B2E",
              "rim": "#FFB38F", "depth": 18, "max_yaw_deg": 34, "width_world": 2.3 },
  "format": { "width": 1080, "height": 1350, "fps": 30 },
  "audio": { "lufs": -14, "true_peak": -1.5 },
  "voice": { "provider": "elevenlabs", "model": "eleven_v3", "voice_id": "",
             "settings": { "stability": 0.5, "similarity_boost": 0.75, "use_speaker_boost": true },
             "seed": 20261208, "words_per_second": [1.7, 2.2] },
  "rules": { "banned_chars": ["—", "–", "!"], "banned_phrases": ["game changer", "seamless"],
             "no_emoji": true, "min_primary_px": 34, "min_secondary_px": 24, "fictional_only": true }
}
```
Keep the colour keys (templates use them). You can add more. Each key becomes `--key-name` in CSS.

### Logo
Templates need **filled SVG paths only**: no `<text>`, no strokes, no masks, no gradients. This matters most for the 3D logo, which three.js extrudes from the SVG.
- If you have a vector logo, outline its text and strokes in your editor, then export one SVG per colour (`logo-ink.svg`, `logo-light.svg`, and so on).
- To make a simple logo from a mark and a word, put your mark's path data in `mark.txt` (a 100 x 100 box) and run:
  ```bash
  .venv/bin/python skills/build-video/scripts/logo_svg.py --mark brands/mybrand/mark.txt --text MYBRAND \
      --font brands/mybrand/fonts/YourFont-Bold.ttf --out-dir brands/mybrand \
      --colors ink=#111111 light=#FFFFFF accent=#E4572E
  ```
- The logo always sits on the background, never inside a box or a plate.

### Fonts
Put TTF or OTF files in `brands/mybrand/fonts/` and point `fonts.display` and `fonts.body` at them. Variable fonts work (`"weight": "100 900"`). **Ship only fonts whose licence allows embedding and redistribution** (OFL fonts such as Geist, Inter or IBM Plex do). Keep the licence file next to them and set `fonts.license`.

### Voice
Pick a voice in the ElevenLabs voice library, paste its id into `voice.voice_id`, and set a `seed` so takes can be repeated. Leave it empty for music-only work.

### Rules
`rules` drives the copy checks in QA and in image posts: banned characters (for example em dashes or exclamation marks if your style bans them), banned phrases, emoji, and minimum text sizes. Add the phrases your brand never uses.

Then point productions at it: `new_production.py ... --brand brands/mybrand/brand.json`.

---

## Walkthrough: from competitors to a finished video

The commands below run from the repository root. Paths under `data/` and `work/` are git-ignored: they hold other people's content and must stay on your machine.

### 1. Collect posts (`scrape`)
**With Apify** (LinkedIn company pages, people and searches; costs money, so the cap is required):
```bash
cp skills/scrape/assets/apify-inputs/linkedin-company-posts.json data/in-companies.json   # edit: your target pages
python3 skills/scrape/scripts/apify_run.py --actor harvestapi~linkedin-company-posts \
    --input data/in-companies.json --max-usd 0.50 --out data/raw/companies.json --dry-run      # estimate, no call
python3 skills/scrape/scripts/apify_run.py --actor harvestapi~linkedin-company-posts \
    --input data/in-companies.json --max-usd 0.50 --out data/raw/companies.json               # real run
python3 skills/scrape/scripts/apify_run.py --actor harvestapi~linkedin-company \
    --input skills/scrape/assets/apify-inputs/linkedin-company.json --max-usd 0.20 --out data/raw/followers.json
python3 skills/scrape/scripts/normalize.py linkedin data/raw/companies.json --source "competitor page" \
    --followers data/raw/followers.json --out data/posts.jsonl
```
**Bring your own data** (no key): export posts from any tool to CSV (columns in `skills/scrape/references/byo-data.md`):
```bash
python3 skills/scrape/scripts/normalize.py csv my-export.csv --source manual --out data/posts.jsonl --append
```
**Public YouTube** (no key):
```bash
cp skills/scrape/assets/apify-inputs/youtube-channels.json data/yt.json                   # edit: channels and searches
.venv/bin/python skills/scrape/scripts/yt_crawl.py --config data/yt.json --out data/raw/youtube
python3 skills/scrape/scripts/normalize.py youtube data/raw/youtube --out data/posts.jsonl --append
```

### 2. Rank (`rank`)
```bash
python3 skills/rank/scripts/build_library.py data/posts.jsonl --out-dir data
```
This prints the shortlist. Each post's lift is its engagement divided by its own account's median, so a small account's breakout can outrank a big account's average post. Read `library.csv`, drop confounded posts (hiring, funding, events), and score the craft of the rest with `skills/rank/references/rubric.md`.

### 3. Download and reverse engineer (`reverse-engineer`)
```bash
python3 skills/scrape/scripts/download.py data/shortlist.json --out data/videos --only v01,v02,v03
skills/reverse-engineer/scripts/contact_sheet.sh data/videos/v01.mp4 work/v01
python3 skills/reverse-engineer/scripts/shots.py data/videos/v01.mp4 work/v01
```
Fill `work/v01/BREAKDOWN.md` section by section, following `skills/reverse-engineer/references/method.md`: how it was made, look, sound, structure, packaging, a craft score, what to adopt and what never to copy. If you want the optional deep pass, use rea-video (`references/rea-video.md`). When you are done: `download.py --purge data/videos`.

### 4. Write scripts (`script`)
Fill `skills/script/templates/script.md` for each video. Every script needs:
- a modelled-on line;
- a beat table with times;
- a sound plan (music only, or narrated);
- the claims it uses;
- the fictional names it uses.

Check each script against your brand rules before anyone builds it.

### 5. Build (`build-video`)
```bash
python3 skills/build-video/scripts/new_production.py launch-film --template music-only \
    --brand brands/mybrand/brand.json --title "Launch film"
# edit productions/launch-film/cues.py (copy, beats), template.html (scenes), music/arrangement.js (score)
python3 skills/build-video/scripts/run.py productions/launch-film
```
For a voiced film use `--template narrated`, write the lines in `production.json`, and set `ELEVENLABS_KEY_FILE` (without a key you get placeholders). Preview stills before a full render:
```bash
python3 skills/build-video/scripts/run.py productions/launch-film --steps cues,build
(cd productions/launch-film/film && ../../../skills/build-video/scripts/hf.sh snapshot --at 1,4,8,12 --no-end -o ../qa/snap)
(cd productions/launch-film/film && ../../../skills/build-video/scripts/hf.sh check --json)
```

### 6. QA (`qa`)
`run.py` runs QA as its last step. To run it on its own, with the extra checks:
```bash
python3 skills/qa/scripts/qa.py productions/launch-film/renders/launch-film.mp4 --production productions/launch-film --asr --upstream
```
Then do a human round with `skills/qa/references/checklist.md`:
1. Look at the contact sheet and the first frame.
2. Watch with sound on, then with sound off.
3. Fix what you find and re-render.

Do at least two rounds.

### 7. Image posts (`image-posts`)
```bash
python3 skills/image-posts/scripts/new_post.py launch-post --brand brands/mybrand/brand.json
# edit posts/launch-post/post.html and screen.html
node skills/image-posts/scripts/shot.mjs posts/launch-post/post.json
```

### 8. Showcase (`showcase`)
List the finished items in a manifest (see `showcase/manifest.json`), then:
```bash
python3 skills/showcase/scripts/build_showcase.py showcase/manifest.json --zip --strict
```
Send the zip or put the folder on any static host. The page loads nothing from the internet. Posting to social platforms is left to a person.

---

## Configuration and environment variables

| Variable | Used by | Meaning |
|---|---|---|
| `APIFY_TOKEN_FILE` / `APIFY_TOKEN` | `apify_run.py` | Your Apify token: a path to a file holding it, or the token itself. The file form is checked first |
| `ELEVENLABS_KEY_FILE` / `ELEVENLABS_API_KEY` | `voice.py`, `sfx.py` | Your ElevenLabs key: a path to a file holding it, or the key itself |
| `CHROME_PATH` | music render, image posts | A specific Chrome or Chromium binary. Otherwise the scripts search `~/.cache/puppeteer`, then your system Chrome |
| `PUPPETEER_CACHE_DIR` | as above | Another place to look for the headless shell |
| `HYPERFRAMES_VERSION` | `hf.sh` | Override the pinned HyperFrames version (0.10.10) |
| `REA_VIDEO_MODELS` | rea-video | Where rea-video keeps its models (default `~/.cache/rea-video/models`) |
| `MOTION_VIDEO_SKILL_DIR` | `qa.py --upstream` | A checkout of motion-video-skill, for its `verify.sh` |
| `REA_COMMIT`, `MVS_COMMIT` | the setup scripts | Override the pinned upstream commits |

`hf.sh` always sets `HYPERFRAMES_NO_TELEMETRY=1` and `DO_NOT_TRACK=1`.

Per-production settings live in `production.json`:

| Setting | Controls |
|---|---|
| `music` | seed, UI sound level, master level, fade |
| `audio.music_db` | the music level in the mix |
| `budget.tts_chars`, `budget.new_sfx` | the spending caps |
| `voice.lines` | the voiceover lines |
| `sfx` | the effect prompts |
| `copy_checked_fields` | which cue fields QA lints |

Ranking settings live in a JSON config (`skills/rank/assets/rank-config.example.json`):

| Setting | Controls |
|---|---|
| `weights` | how likes, comments and shares count |
| `min_baseline`, `min_age_days` | how much history an account needs, and how old a post must be |
| `confound_regex` | posts whose engagement comes from outside the content |
| `relevant_regex` | which posts belong to your topic |
| `shortlist` | the shortlist size and mix |

---

## Folder layout and data schemas

```
video-reverse-engineer/
├── README.md  LICENSE  THIRD_PARTY.md  CONTRIBUTING.md  .env.example  requirements*.txt
├── brands/acme/              demo brand: brand.json, logo SVGs, Geist fonts (OFL)
├── productions/acme-week/    demo film sources (production.json, cues.py, template.html, music/, NOTES.md)
├── posts/acme-focus/         demo image post (post.json, post.html, screen.html)
├── showcase/manifest.json    demo showcase manifest
├── skills/
│   ├── competitor-video-workflow/   SKILL.md, references/ (pipeline, ethics)
│   ├── scrape/      scripts/ (apify_run, normalize, yt_crawl, yt_fetch_slow, download), assets/apify-inputs/, references/
│   ├── rank/        scripts/build_library.py, assets/rank-config.example.json, references/rubric.md
│   ├── reverse-engineer/  scripts/ (contact_sheet, shots, mosaic, faces, rea_video_setup), templates/breakdown.md
│   ├── script/      templates/ (script.md, build-brief.md), references/writing.md
│   ├── build-video/ scripts/ (run, new_production, build, voice, sfx, mix, render_music, hf.sh, logo_svg),
│   │                templates/ (score-kit.js, music-only/, narrated/), references/
│   ├── qa/          scripts/ (qa, asr_check, verify_upstream_setup), references/checklist.md
│   ├── image-posts/ scripts/ (shot.mjs, new_post), templates/ (base.css, phone.html, phone-post/)
│   └── showcase/    scripts/build_showcase.py, assets/manifest.example.json
├── scripts/         setup.sh, demo.sh
├── tests/           unit and smoke tests, fictional fixtures
└── docs/media/      README images
```
Git-ignored working folders:
- `data/`: raw scrapes, posts, library and videos;
- `work/`: breakdowns;
- in each production: `film/`, `audio/`, `sfx/`, `renders/` and `qa/`;
- `posts/*/out/`;
- `showcase/site/`;
- `.deps/`: upstream checkouts;
- `.venv/`.

### Schemas
| File | Defined in | Key fields |
|---|---|---|
| `posts.jsonl` | `skills/scrape/references/schema.md` | `id`, `platform`, `source`, `account`, `account_followers`, `is_repost`, `date`, `url`, `media`, `video_url`, `likes`, `comments`, `shares`, `views`, `text` (full caption, line breaks kept) |
| `library.csv` | `skills/rank/scripts/build_library.py` | every post with `E` (likes + 2 x comments + 3 x shares), `basis`, `account_median`, `lift`, `R_per_1k` (per 1,000 followers), `engagement_score`, `confound`, full `text` |
| `shortlist.json` | same | `vid` (`v01`...), plus the library fields of the videos to study |
| `breakdown.json` (`vre.breakdown.v1`) | `skills/reverse-engineer/references/method.md` | probe data, shots with times and frames, loudness, silences |
| `production.json`, `cues.json` | `skills/build-video/references/pipeline.md` | `cues` (every time and every on-screen string), `clips`, `voice`, `sfx` |
| `post.json` | header of `skills/image-posts/scripts/shot.mjs` | `brand`, `strict`, `shots[]` (`page`, `out`, `w`, `h`, `transparent`, `hash`, `lint`) |
| showcase manifest | header of `skills/showcase/scripts/build_showcase.py` | `title`, `intro`, `brand`, `items[]` (`type`, `title`, `file`, `caption`, `notes`, `qa`, `poster_t`) |
| `qa.json` | `skills/qa/scripts/qa.py` | `verdict`, `duration`, `lufs`, `true_peak`, `rows` |

---

## Costs

| Item | Cost | Control |
|---|---|---|
| Apify LinkedIn post actors (`harvestapi`) | about $2 per 1,000 posts (check the actor page) | `--max-usd` hard cap per run, `--dry-run` estimate |
| Apify company follower counts | about $4 per 1,000 companies | same |
| A first research pass (15 to 25 accounts, several searches) | about $15 to $25 in total | plan runs in `skills/scrape/references/apify.md`; a smoke test is about $0.10 |
| ElevenLabs text to speech | billed per character; a 30-second film is about 400 to 600 characters per take | `budget.tts_chars`, cache by request hash, `--only` for retakes |
| ElevenLabs sound effects | billed per generation | `budget.new_sfx`, `--max-new`, cache; most UI sounds are synthesised for free |
| HyperFrames, three.js, GSAP, FFmpeg, yt-dlp, rea-video, whisper | free and local | (compute only) |

Prices are what we saw when we wrote this. Check the provider's pricing page before you spend.

---

## Testing

```bash
python3 -m unittest discover tests     # 13 tests, about 2 s, no network, no keys
scripts/demo.sh                        # end-to-end render; QA must say PASS
```
The tests cover:
- the normaliser keeps full captions;
- dedupe on `--append`;
- lift and the shortlist;
- Apify with no token exits cleanly (code 3) and the dry run works;
- `new_production` and `new_post` point at the brand;
- the music-only and narrated cue sheets (with placeholder voice);
- the build fills every placeholder and fails on an unknown one;
- the QA flat-frame gate catches an empty stretch and passes a busy video;
- the showcase copies media, marks missing files, escapes captions and loads nothing remote.

Tests that need ffmpeg or `node_modules` skip when those are missing.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `No headless Chrome found` | Run `scripts/setup.sh`, or set `CHROME_PATH` to a Chrome or Chromium binary |
| `missing gsap/dist/gsap.min.js: run npm ci` | `cd skills/build-video && npm ci` (and the same in `skills/image-posts`) |
| HyperFrames needs a newer Node | Use Node 22.19 or newer (`node -v`) |
| `ModuleNotFoundError` for `yt_dlp`, `fontTools`, `cv2` | Install `requirements.txt` or `requirements-optional.txt` into `.venv` and run the script with `.venv/bin/python` |
| Contact sheets have no time labels | Your FFmpeg has no `drawtext` filter (built without libfreetype). The sheets still work: frame k is at k / fps seconds. Install an FFmpeg build with freetype for labels |
| `unfilled placeholders in template.html` | A `__NAME__` in the template has no matching cue. Add it to `cues.py` (or `clips`) or remove it |
| The `loudness` or `true-peak` gate fails | Re-run `--from mix`. If one hit is far louder than the rest, lower it in `arrangement.js`. The mix uses a limiter rather than flattening the whole track |
| The `flat` gate fails | There is an empty frame between scenes. Overlap the scene clips by a few frames or hold the previous scene |
| The `voice` gate fails | The film still has placeholder lines. Set the ElevenLabs key and a `voice_id`, then run `--from voice` |
| `this run would bill N characters, above the cap` | Raise `budget.tts_chars` or use `voice.py --only N3` for one line |
| The Apify run stops early | It reached `--max-usd`. The partial dataset is saved; raise the cap if you need more |
| YouTube says "confirm you're not a bot" or HTTP 429 | Slow down: run `yt_fetch_slow.py` on `missing_ids.txt` later, and update yt-dlp |
| The 3D logo looks washed out or flat | The logo SVG must be filled paths. Check `logo3d` colours, and keep `max_yaw_deg` at 34 or less |
| Text overlaps or is cut off in a still | `shot.mjs` reports what it can measure. Overlaps need a look at the PNG |

## FAQ

**Do I need Claude Code?** No. Every step is a plain script with a `--help`. The `SKILL.md` files make the steps easy for an agent to run, but you can run everything by hand.

**Can I use this without scraping?** Yes. Bring a CSV, or skip research completely and start at `build-video` with your own script.

**Why HTML for video?** Because the film is code: type is crisp, every brand colour is exact, layouts are measurable (`hf.sh check`), renders are repeatable, and an agent can edit and re-render it in seconds.

**Why a coded score instead of a music library?** It is original, licence-free, and cut to the picture: every hit reads the same cue sheet as the visuals, so sound and picture cannot drift. You can drop in a licensed track instead (see `music-arrangement.md`).

**Can I make other formats (1080 x 1920, 1080 x 1080)?** Yes. Set `format` in `brand.json`, or `width`, `height` and `fps` in `production.json`. Template layouts assume 4:5, so adjust the scenes.

**Other platforms?** The schema and ranking are platform-neutral. Add an Apify actor input and a small mapping in `normalize.py`, or export to CSV.

**Which models does the speech check use?** Whisper large-v3-turbo: through mlx-whisper on Apple silicon, faster-whisper elsewhere. Both download on first use.

---

## Ethics and legal notes

Use this toolkit to **learn formats, not to take content.** In short:
- **Copy patterns, never assets.** You may borrow structure, pacing and packaging ideas. Never reuse anyone's footage, frames, music, voice, logo, characters or copy.
- **Keep their content local.** Scraped data, downloads, frames, transcripts and captions stay in git-ignored `data/` and `work/`. Do not publish them, and delete downloads after the analysis.
- **Fictional people and companies.** Everyone on screen is fictional, or has given written permission. Use reserved domains (`example.com`, `.example`). Every number is sourced or tagged "Sample data". Never clone a real person's voice without their consent.
- **Respect platform terms and privacy law.** Scrape only public posts, at modest volume, through providers that operate within the platform's terms. Collect only what you need, and leave comments and reactions off unless you need them. GDPR and similar laws apply to personal data in posts.
- **Check the licences** of fonts, generated voices, effects and any music you add, for commercial use.

Read the full note in [`skills/competitor-video-workflow/references/ethics.md`](skills/competitor-video-workflow/references/ethics.md). This is not legal advice.

---

## Licence and credits

MIT, Copyright (c) 2026 Amine Mosbah. See [`LICENSE`](LICENSE).

This toolkit stands on:
- [HyperFrames](https://github.com/heygen-com/hyperframes) (Apache 2.0);
- [three.js](https://threejs.org) (MIT);
- [GSAP](https://gsap.com) (Standard licence);
- [Puppeteer](https://pptr.dev) (Apache 2.0);
- [FFmpeg](https://ffmpeg.org);
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) (Unlicense);
- [rea-video](https://github.com/JuneYaooo/rea-video) (Apache 2.0);
- [motion-video-skill](https://github.com/unclejobs-ai/motion-video-skill) (MIT);
- Whisper ports ([mlx-whisper](https://github.com/ml-explore/mlx-examples), [faster-whisper](https://github.com/SYSTRAN/faster-whisper));
- the [Geist](https://github.com/vercel/geist-font) typeface (OFL).

They are installed from upstream at pinned versions, not vendored. Details are in [`THIRD_PARTY.md`](THIRD_PARTY.md).

Acme is a made-up brand, and every account in the test fixtures is fictional.
