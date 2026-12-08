# Build brief (shared by every builder in a series)

You are building ONE video. Your section of `<series>.md` is the script; the rules at its top are hard rules.

## Read first
1. Your section of the script and the series rules.
2. The reference: its `BREAKDOWN.md`, contact sheet and storyboard. Pull your own frame strip if the video is local.
3. The base template's `NOTES.md` (the `build-video` skill templates) for the exact pipeline.

## Quality bar
- Motion graphics with depth: layered cards, soft shadows, eased motion, a real music bed. Flat 2D drafts get sent back.
- Logo: no box around it. A 3D logo turn starts at 40 degrees or less, is never edge on, and reads from its first frame.
- Fill the frame. Do not cram content into the top 60%.
- No frame near empty for more than 0.3 s. No two UIs ghosting over each other.
- Nothing decorative crosses free-standing text; use a soft background-coloured scrim behind it.
- Text: primary 34 px or more, secondary 24 px or more (at 1080 wide). Phone readability matters.
- Hook text fully on screen from frame 0 or very early, held at least 0.5 s before it leaves.
- Clicks: the cursor lands exactly on the button. Measure the target from the layout.
- Frame 0 works as a thumbnail.

## Content rules
- Copy rules and banned phrases: `brand.json` `rules`.
- Fictional companies and people only; list the names you used so the next builder does not reuse them.
- Only the claims your section lists. Numbers sourced or tagged "Sample data".

## Pipeline and checks
- Start from a template: `python3 <skills>/build-video/scripts/new_production.py <slug> --template music-only|narrated --brand <brand.json>`.
- Write your own score in `music/arrangement.js` so this video does not sound like the others; lock tempo and hits to your beats.
- Mix to -14 LUFS integrated, true peak at or below -1 dBTP.
- QA with the `qa` skill: technical gates must PASS; look at the contact sheet and stills at every beat change; for narrated videos run the speech check.
- At least two QA rounds: render, contact sheet, compare with the reference and the checklist, fix, re-render. Keep evidence in `qa/r1`, `qa/r2`.

## Deliverables
- `renders/<slug>.mp4`, `qa/final-1fps.jpg`, a cover frame PNG, and `NOTES.md`: output specs, pipeline, beats with times, claims used, QA rounds, anything a human must check.
