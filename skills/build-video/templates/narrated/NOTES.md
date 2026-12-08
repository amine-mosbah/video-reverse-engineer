# narrated template

A voiced explainer: each voice line gets a headline that lights up word by word as it is spoken, captions with the active word highlighted, a dark background with a drifting dot grid, and the 3D logo end card.

The voice is the clock. `cues.py` places each line after the previous one plus `gap`, and every visual cue comes from the line timings (ElevenLabs returns character timestamps; placeholders use an even estimate).

Change, in this order:
1. `production.json`: the `voice.lines` (`text` is spoken, `screen` is the headline, the last line has `"end": true`), `gap`, the budget.
2. The brand's `voice.voice_id` (pick a voice in the ElevenLabs voice library). Without a key, `voice.py` writes silent placeholders so you can time and preview the film; with a key and no voice id it stops. QA fails the voice gate until real audio exists. The run stops before billing more than `budget.tts_chars` characters.
3. `template.html`: background, headline style, any product UI between lines.
4. `music/arrangement.js`: keep the bed sparse under speech; the mix ducks it under each line.

Check pronunciation of the brand name with `qa.py --asr` before anyone else hears it.
