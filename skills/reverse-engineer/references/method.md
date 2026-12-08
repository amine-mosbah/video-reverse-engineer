# Reverse-engineering method

The goal is to learn **how a video works** (format, pacing, devices, sound, packaging) well enough to
make a different video of your own with the same strengths. The goal is never to copy it.

## 1. Screen before you study
- Rank first (the `rank` skill) so you study what over-performed for its own account, not what is merely big.
- Make a mosaic of the shortlist's thumbnails (`mosaic.sh`) and a contact sheet per candidate (`contact_sheet.sh`). Ten seconds per sheet is enough to drop formats you cannot or will not make (live events, interviews, a founder on camera when nobody on your side will appear).
- Optional: `faces.py` for the share of frames with a person on camera, when you are looking for no-presenter formats.

## 2. First pass, measured
`shots.py <video> work/<id>` gives the facts a model cannot guess: duration, size, fps, cut times, shots per 10 seconds, average shot length, loudness, silences, a frame per shot and a storyboard. It also writes `BREAKDOWN.md` with the shot table pre-filled.

For a deeper pass (stems, tempo, key, sound effect times, OCR of on-screen text, a shot-by-shot "how was it made" with probabilities), run rea-video (`rea-video.md`).

## 3. Look, frame by frame
Read the contact sheet, the first 2 seconds strip and the storyboard. For each shot fill in:
- **What is on screen:** the subject, the UI, the words.
- **How it was likely made:** code or motion design, screen recording, live footage, stock, 3D, AI video, avatar. Look for tells: perfectly flat colour and vector edges (code), cursor and real UI chrome (screen recording), sensor noise and depth of field (live), garbled text and morphing hands (AI video).
- **Motion:** camera moves (push, drift, orbit), transitions (cut, wipe, morph, match cut), eases (snappy expo out, slow sine), what moves on the beat.
- **Type:** how words enter (typed with a caret, word by word, masked slide, blur in), size relative to the frame, weight, colour of the highlight.
- **Sound on the shot:** voice line, music change, effects.

## 4. Listen
Listen once with the picture and once without. Note voice pace (words per second; 1.7 to 2.2 reads as calm), number of voices, music tempo and where it changes, and which actions get a sound (clicks, pops, whooshes, typing). With rea-video stems you can listen to each layer alone.

## 5. Structure
Write the timed script or on-screen text and give each beat its job: hook, premise, the viewer lives the problem, the turn, proof, product, call to action. Then write **the pattern in one line**. The pattern is the thing you will reuse; for example: "premise, the viewer lives the attack in first person, the reveal that it was a simulation, the product builds that exact scenario, logo".

## 6. Packaging
- Is the first frame a thumbnail? If not, which frame would be?
- The caption's first line: a number, a question, a claim, a scenario? Does it earn the "see more"?
- Length, aspect ratio, captions burned in, works muted, the call to action, hashtags.

## 7. Score and decide
Score with the craft rubric (`rank/references/rubric.md`, Part C), with evidence for every score. Then write two lists:
- **What to adopt:** the structure, pacing and devices, in your words and your look.
- **What not to copy:** their wording, assets, characters, music, colour scheme and layout one to one; any real brand they stage (rebuild scenes with fictional companies); anything your claims or copy rules forbid.

Finish with **how we would build ours**: which shots become code (most motion design and UI does), which need real material, what the sound needs, and the rough cost (usually only the voice).

## Output layout
```
work/<id>/
  BREAKDOWN.md        the filled sheet (this is the deliverable)
  breakdown.json      measured facts (schema below)
  storyboard.jpg, shots/   frames, local only
  <id>.sheet.jpg, <id>.first2s.jpg   contact sheets
```
Keep everything under `work/` or `data/`, both git ignored: frames and stems of someone else's film are for your analysis only.

## breakdown.json (vre.breakdown.v1)
| Field | Meaning |
|---|---|
| `source` | `file`, `duration`, `width`, `height`, `fps`, `aspect`, `has_audio` |
| `shots[]` | `index`, `start`, `end`, `duration`, `frame` |
| `cuts_per_10s`, `avg_shot_s` | rhythm |
| `audio` | `lufs`, `true_peak`, `lra`, `silences[[start,end]]`, `present` |
| `beats[]` | to fill: `{t, role, text, screen}` |
| `hook`, `type[]`, `motion[]`, `music`, `voice`, `sfx[]` | to fill |
| `packaging` | `caption_first_line`, `cta`, `hashtags[]`, `thumbnail_frame_s` |
| `made_with`, `adopt[]`, `avoid[]` | to fill |

The `script` skill reads `BREAKDOWN.md` (and `breakdown.json` when filled) to write a new script "modelled on" the reference.
