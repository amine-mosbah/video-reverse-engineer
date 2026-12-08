# music-only template

A product film with no voice: a hook, a turn, the product doing one job, an end card with the 3D logo. 120 BPM, about 17 seconds.

Change, in this order:
1. `production.json`: title, `music.seed`, and `copy_checked_fields` if you add copy fields.
2. `cues.py`: the copy (hook lines, turn line, task and meeting labels, end line) and the `BEATS` table. Every scene starts on a beat. The assertions at the bottom keep reading time honest (a line needs about 0.3 s per word on screen after it finishes typing).
3. `template.html`: the scenes. The calendar is one example of a product moment; replace it with your product's own UI, drawn in HTML and CSS from brand tokens (`var(--accent)` and so on). Keep the 3D logo end card.
4. `music/arrangement.js`: key, tempo feel, instruments. Keep hits on cues.

Run `python3 ../../scripts/run.py <production>` after each change, then look at `qa/` before the next one.
