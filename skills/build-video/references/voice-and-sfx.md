# Voice and sound effects (ElevenLabs)

Both are optional. Without a key, `voice.py` writes silent placeholder lines (so a narrated film can still be timed, built and previewed) and `sfx.py` exits cleanly. QA fails the voice gate while any placeholder is in the film.

## Keys
Put the key in a file outside the repo and point to it, or export it directly:
```bash
export ELEVENLABS_KEY_FILE=$HOME/.config/elevenlabs.key   # preferred: the key never sits in your shell history
export ELEVENLABS_API_KEY=...                              # alternative
```
The scripts read the key, send it in the `xi-api-key` header and never print or write it.

## Voice (`voice.py`)
- Model `eleven_v3`, endpoint `text-to-speech/{voice_id}/with-timestamps`: you get the audio and character timings in one call. The timings drive the captions and the headline highlights.
- Voice id, model, settings and seed live in `brand.json` `voice` (a production can override them). Choose a voice in the ElevenLabs voice library and paste its id.
- Lines live in `production.json` `voice.lines`: `text` is the script, `tts_text` (optional) is what gets sent. Use `tts_text` for pronunciation fixes (spell a name phonetically) and to remove leading ellipses, which make the voice pause oddly.
- **Cache:** every line is stored under a hash of voice, model, settings, seed and text. Re-running never bills a cached line. Copy `audio/<id>.mp3` and `.json` between productions to reuse a line.
- **Retakes:** if a take swallows or mispronounces a word, change the seed for that line only (`"seed": ...` on the line) and run `voice.py --only N3`.
- **Cap:** the run stops before billing more than `budget.tts_chars` characters (or `--max-chars`).
- Pace: the brand's `words_per_second` range sets placeholder lengths. Write lines for about 2 words per second; faster than about 2.4 feels rushed on a phone.

## Sound effects (`sfx.py`)
- Endpoint `sound-generation`, model `eleven_text_to_sound_v3` (falls back to v2). Prompts live in `production.json` `sfx`: `{"whoosh": {"prompt": "soft airy whoosh, short, clean", "dur": 0.8}}`.
- `cues.json` `sfx` places them: `{"id": "whoosh", "t": 9.6, "db": -8}`.
- Cached by prompt and duration in `sfx/`. `budget.new_sfx` (or `--max-new`) caps new generations per run.
- Before generating, ask whether the kit already has it: `click`, `pop`, `typing`, `whoosh`, `shimmer`, `thud` and `boom` are synthesised for free and land exactly on the cue.

## Mixing
`mix.py` places the voice lines, ducks the music under them with a sidechain compressor, adds the effects, and normalises to the brand target (default -14 LUFS integrated, -1.5 dBTP true peak) in two passes. When linear loudnorm cannot reach the target under the ceiling it uses a measured static gain into a limiter instead of letting loudnorm switch to dynamic mode.

## Checks that only listening catches
- An effect or a bell run on top of a key word masks it. Run `qa.py --asr`: if speech recognition misses a word, a person on a phone will too. Move the effect, not the word.
- The brand name must be heard clearly in the first and the last line.
- The music must not be louder than the voice in any line; QA cannot judge that, so listen.

## Costs (check current pricing)
Text to speech bills per character; a 30 second film is about 400 to 600 characters per take. Sound effects bill per generation. The caps above keep a run from surprising you.
