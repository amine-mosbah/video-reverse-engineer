# Contributing

Thanks for helping. Small, focused pull requests are easiest to review.

## Ground rules
- **No third-party content.** Never commit scraped data, downloaded videos, frames, transcripts, captions, logos or brand assets of real companies. Fixtures use fictional accounts and `example.com` URLs. `data/` and `work/` are git-ignored for a reason.
- **No keys.** Keys live outside the repo and are read from `*_FILE` or plain environment variables. Scripts never print them.
- **Paid calls are opt-in.** Anything that spends money needs a key, a hard cap and a dry run, and must exit cleanly (exit 3 for "skipped, no key") when the key is missing.
- **Pin versions.** npm packages exact, Python extras with `==`, upstream git dependencies by commit. Prefer installing upstream over copying code in; if you must copy, keep the licence header and add it to `THIRD_PARTY.md`.
- **Deterministic renders.** No `requestAnimationFrame`, timers, `Date` or unseeded random in templates (see `skills/build-video/references/hyperframes.md`).

## Skills
Each skill is a folder in `skills/` with a `SKILL.md` (YAML front matter `name` and `description`, then a short guide), plus `scripts/`, `references/`, `templates/` and `assets/` as needed. Keep `SKILL.md` short; move detail into `references/`. A skill must work on its own from documented file inputs and outputs.

## Before you open a pull request
```bash
python3 -m unittest discover tests      # fast, no network, no keys
scripts/demo.sh                         # renders the demo film, post and showcase; QA must PASS
```
If you change a template, attach the contact sheet from `qa/` and say what you looked at.
