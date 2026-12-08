# acme-week (demo production)

A 16.75 second, music-only product film for the fictional brand Acme. It needs no API keys.

- Template: `music-only` (copied with `new_production.py`).
- Story: a messy week (hook), the turn ("one click"), focus blocks fly into the calendar, the plan is approved, then the 3D logo end card.
- Clock: 120 BPM. Every visual beat sits on a beat or half beat (see `cues.py`).
- Music: `music/arrangement.js`, F major, rendered offline from `score-kit.js`. UI sounds (typing, clicks, whooshes) are synthesised in the same pass, so they land on the frame.

Build it:

```bash
python3 skills/build-video/scripts/run.py productions/acme-week
```

Last verified result: 1080x1350, 30 fps, 16.77 s, -14.1 LUFS integrated, -1.9 dBTP true peak, `qa.py` PASS, upstream `verify.sh` PASS.

Outputs (git-ignored): `renders/acme-week.mp4`, `qa/QA.md`, `qa/acme-week.contact-1fps.jpg`.
