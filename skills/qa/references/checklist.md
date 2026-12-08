# QA checklist for short social videos

Use it on every round. Write findings with timestamps. "Fine but flat" is a finding.

## Frame and layout
- [ ] The frame is filled in every beat. Nothing crammed into the top 60%; no big dead area at the bottom.
- [ ] No frame near empty for more than 0.3 s (scene exits overlap the next entrance by a beat).
- [ ] No two UIs ghosting over each other during a transition.
- [ ] Nothing decorative crosses free-standing text. A soft scrim in the background colour sits behind text over busy areas.
- [ ] Content stays inside the action-safe area; captions and key text inside title-safe.
- [ ] Layer order is right: a moving element never slides under the thing it should sit on.

## Text
- [ ] Primary text 34 px or more, secondary 24 px or more at 1080 wide. Check at phone size.
- [ ] Hook text fully on screen from frame 0 or very early, held at least 0.5 s before it leaves.
- [ ] Every line holds long enough to read: at most about 3 words per second on screen.
- [ ] Typed text: the caret appears only with its text, never blinking over an empty area.
- [ ] On-screen copy matches the script exactly; brand copy rules hold in UI labels and URLs too.
- [ ] Captions burned in for every spoken line, readable, not covering the action.

## Motion
- [ ] Eased motion everywhere (no linear slides), with depth where it fits: layered cards, soft shadows, a slow camera drift.
- [ ] Something changes every 2 to 4 s.
- [ ] Clicks: the cursor tip lands exactly on the button (target measured from the layout), with a press.
- [ ] Gauges, labels and colours agree on every frame, including mid tween. Numbers are a function of time.
- [ ] No count or label shows a wrong intermediate state (for example "0" before a counter starts).

## Logo and end card
- [ ] Logo with no box around it.
- [ ] A 3D logo turn starts at 40 degrees or less, is never edge on, and reads from its first frame.
- [ ] The logo appears only after the previous scene has left.
- [ ] The end card is centred in the frame, not stuck in the top half. The same end line as the rest of the series.

## Sound
- [ ] Integrated loudness about -14 LUFS, true peak at or below -1 dBTP (qa.py).
- [ ] Music hits land on the cues (the turn, the click, the logo). Typing sounds stop when the typing stops.
- [ ] The voice sits clearly above the music (ducked), at 1.7 to 2.2 words per second, every word heard (asr).
- [ ] No sound effect fires on something that is not on screen.

## Content
- [ ] Only approved claims. Numbers are sourced in the caption or tagged "Sample data" on screen.
- [ ] Every company, person, email and domain in a staged scene is fictional.
- [ ] No staged scene asks for something your rules forbid (for example a password).

## Packaging
- [ ] Frame 0 works as a thumbnail. If not, pick a cover frame and export it.
- [ ] The post caption's first line is written and checked against the copy rules.
