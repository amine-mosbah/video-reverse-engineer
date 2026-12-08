# Writing a score

Every film gets its own original score, written as code. It renders offline (Web Audio `OfflineAudioContext` in headless Chrome), so it is exactly the same on every run and every hit lands on the frame it was written for. No library track, no licence question.

## How it fits together
- `templates/score-kit.js` is the instrument rack: `createKit(ac, opts)` returns the instruments below plus helpers.
- `<production>/music/arrangement.js` defines `function arrange(k, C)`. `k` is the kit, `C` is the `cues` object from `cues.json` (times in seconds).
- `scripts/render_music.mjs` loads both into a blank page, calls `window.renderMusic(C, opts)` and writes `film/assets/music.wav` (48 kHz stereo, cut to `C.duration` with a fade). Options come from `production.json` `music`: `seed`, `sfx_level`, `master`, `fade`.

## The kit
| Group | Calls |
|---|---|
| Drums | `kick(t, v, duck)` (ducks the bass and pad bus), `snap`, `clap`, `shaker(t, v, pan)`, `hat(t, v, open)` |
| Low end | `sub(t, note, dur, v)`, `bass(t, note, dur, v)` |
| Harmony | `pad(t0, t1, notes, v, cutoff, attack, release)`, `keys(t, note, v, pan, len)` (soft FM piano) |
| Top | `pluck(t, note, v, pan, cutoff)` (arps), `bell(t, note, v, pan)` |
| Transitions | `swell(t0, t1, v)` (riser into a hit), `boom(t, v, f)` (low impact), `whoosh(t, dur, v, up)` |
| UI sounds | `tick`, `typing(t0, t1, cps, v)`, `click`, `pop(t, v, pitch)`, `shimmer(t, v, root)`, `thud` |
| Helpers | `m("F#3")` and `ms([...])` note names to MIDI (flats only: `Bb`, `Eb`), `hz(midi)`, `rnd()` seeded random, `B` the beat length |

UI sounds go to their own bus (level `sfx_level`), so a music-only film gets its clicks and typing with no API at all.

## Method
1. **Pick the clock.** A music-only film is cut to a BPM grid (`cues.py` `BEATS`); a narrated film is cut to the voice, and the music follows the cues it is given.
2. **One section per scene.** Read the section boundaries from `C` (`C.open`, `C.turn`, `C.end`). Never hardcode a time that also exists in the picture.
3. **Contrast at the turn.** The film's turn (problem to answer) wants the biggest change: drop the drums, change mode (major to relative minor and back), half time, or a hard stop after a riser.
4. **Hit what the eye sees.** A pop for each card that lands, a click on each cursor press, a whoosh on fast moves, a bell run as the logo turns. The cue times already exist; use them.
5. **Leave room for words.** Under a voice, keep the bed sparse in 300 Hz to 3 kHz (pads low, no melody), and stop the drums a beat before the brand name.
6. **End on a bloom.** An add9 or major 7 chord under the end card, bells rising with the logo, a tail that the fade can take.
7. **Change something every film.** Key, tempo, instrument choice, the groove. Ten films with the same score sound like a template.

## Levels
- Write at sensible velocities (0.5 to 1.0); `mix.py` sets the final loudness. Watch for one hit much louder than the rest: the mix handles it with a static gain and a limiter instead of letting loudnorm flatten it.
- Listen on a phone speaker and on headphones. A sub that only headphones hear is fine; a kick that clips the phone is not.

## Licensing
The kit and your arrangement are code you own. If you would rather use a generated or library track, check its licence for commercial social use first (some AI music plans are for personal use only) and drop the file in as `film/assets/music.wav` with the `music` step skipped.
