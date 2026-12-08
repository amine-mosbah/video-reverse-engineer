#!/usr/bin/env python3
"""Mix the film's sound: music bed, voice lines (music ducked under them) and sound effects at their
cues, normalised to the brand's loudness (default -14 LUFS integrated, true peak -1.5 dBTP).

  python3 mix.py <production_dir>

Reads cues.json:
  cues.duration                 the film length (the mix is cut or padded to it exactly)
  voice: [{"id", "t"}]          voice lines (audio/<id>.mp3, or the .wav placeholder) placed at t seconds
  sfx:   [{"id", "t", "db", "dur"?}]   effects from <production>/sfx/<id>.mp3; "dur" trims with a short fade
Missing effect files are skipped with a note (music-only films usually synthesise UI sounds in the score).

Loudness: a two pass loudnorm. When linear loudnorm cannot reach the target under the true peak
ceiling (a mix with one big hit), it would silently switch to dynamic mode and flatten the hits, so
the script measures, applies a static gain and a brick wall limiter instead, then checks the result.
Writes film/assets/mix.wav.
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # works under python -I too
from common import load_production


def measure(cmd_inputs, graph):
    r = subprocess.run(["ffmpeg", "-nostdin", "-y", *cmd_inputs, "-filter_complex", graph + ";[x]loudnorm=print_format=json[o]",
                        "-map", "[o]", "-f", "null", "-"], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-2000:])
    i = r.stderr.rindex("{")
    return json.loads(r.stderr[i:r.stderr.index("}", i) + 1])


def main():
    prod, cfg, brand, _ = load_production(sys.argv[1] if len(sys.argv) > 1 else ".")
    A = os.path.join(prod, "film", "assets")
    cue = json.load(open(os.path.join(prod, "cues.json")))
    D = cue["cues"]["duration"]
    target = cfg.get("audio", {}).get("lufs", brand.get("audio", {}).get("lufs", -14))
    tp = cfg.get("audio", {}).get("true_peak", brand.get("audio", {}).get("true_peak", -1.5))
    music_db = cfg.get("audio", {}).get("music_db", -2.0)

    inputs, chains, labels = ["-i", os.path.join(A, "music.wav")], [], []
    chains.append(f"[0:a]aresample=48000,aformat=channel_layouts=stereo,volume={music_db}dB,apad=whole_dur={D}[m]")
    voice = []
    for v in cue.get("voice", []):
        base = os.path.join(prod, "audio", v["id"])
        f = base + ".mp3" if os.path.exists(base + ".mp3") else base + ".wav"
        if not os.path.exists(f):
            sys.exit(f"missing voice line {v['id']}: run voice.py first")
        voice.append((f, v["t"]))
    k = 1
    if voice:
        vl = []
        for f, t in voice:
            inputs += ["-i", f]
            chains.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(t * 1000)}:all=1[v{k}]")
            vl.append(f"[v{k}]")
            k += 1
        chains.append("".join(vl) + f"amix=inputs={len(vl)}:normalize=0,apad=whole_dur={D},asplit=2[vo][key]")
        chains.append("[m][key]sidechaincompress=threshold=0.02:ratio=5:attack=15:release=350:makeup=1[md]")
        labels += ["[vo]", "[md]"]
    else:
        labels.append("[m]")
    skipped = []
    for s in cue.get("sfx", []):
        f = os.path.join(prod, "sfx", f"{s['id']}.mp3")
        if not os.path.exists(f):
            skipped.append(s["id"])
            continue
        inputs += ["-i", f]
        trim = f"atrim=0:{s['dur']:.3f},afade=t=out:st={max(0, s['dur'] - 0.06):.3f}:d=0.06," if s.get("dur") else ""
        chains.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,{trim}volume={s['db']}dB,adelay={int(s['t'] * 1000)}:all=1[f{k}]")
        labels.append(f"[f{k}]")
        k += 1
    chains.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=first,atrim=0:{D}[x]")
    graph = ";".join(chains)

    m = measure(inputs, graph)
    gain = target - float(m["input_i"])
    out = os.path.join(A, "mix.wav")
    if float(m["input_tp"]) + gain <= tp - 0.1:
        ln = (f"loudnorm=I={target}:TP={tp}:LRA=20:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
              f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
        mode = "linear loudnorm"
    else:  # static gain into a limiter; then a small trim pass so the integrated level lands on target
        lim = 10 ** ((tp - 0.6) / 20)  # sample peak limiter: leave room for inter-sample peaks
        ln = f"volume={gain:.2f}dB,alimiter=limit={lim:.4f}:level=false:attack=1:release=60"
        mode = "static gain + limiter"
    run = lambda chain: subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", *inputs, "-filter_complex",
                                        graph + f";[x]{chain},aresample=48000[o]", "-map", "[o]", "-t", str(D), "-ac", "2",
                                        "-c:a", "pcm_s16le", out], check=True)
    run(ln)
    if mode != "linear loudnorm":
        chk = measure(["-i", out], "[0:a]anull[x]")
        trim = target - float(chk["input_i"])
        if abs(trim) > 0.3:
            ln = f"volume={gain + trim:.2f}dB,alimiter=limit={10 ** ((tp - 0.6) / 20):.4f}:level=false:attack=1:release=60"
            run(ln)
    final = measure(["-i", out], "[0:a]anull[x]")
    print(f"mix.wav: {final['input_i']} LUFS, true peak {final['input_tp']} dBTP ({mode}; before: {m['input_i']} LUFS)"
          f"; {len(voice)} voice lines, {len(cue.get('sfx', [])) - len(skipped)} effect cues"
          + (f"; skipped (no file): {', '.join(sorted(set(skipped)))}" if skipped else ""))


if __name__ == "__main__":
    main()
