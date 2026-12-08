#!/usr/bin/env bash
# Contact sheets for one video: the whole film at a glance, for a human or a model to read.
#   contact_sheet.sh <video> <out_dir> [fps=0.5] [cols=6] [width=320] [max_seconds=180]
# Writes <out_dir>/<name>.sheet.jpg (one frame every 1/fps s, labelled with its time),
#        <out_dir>/<name>.first2s.jpg (frames at 0, 0.5, 1.0, 1.5, 2.0 s: the hook, sound off),
#        <out_dir>/<name>.1s.jpg (the frame at 1.0 s, a thumbnail check).
set -euo pipefail
v=${1:?usage: contact_sheet.sh video out_dir [fps] [cols] [width] [max_seconds]}
out=${2:?out_dir}; fps=${3:-0.5}; cols=${4:-6}; w=${5:-320}; cap=${6:-180}
mkdir -p "$out"
name=$(basename "${v%.*}")
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$v" | cut -d. -f1)
[ -z "$dur" ] && dur=60
[ "$dur" -gt "$cap" ] && dur=$cap
n=$(python3 -c "import math;print(max(1,math.ceil($dur*$fps)))")
rows=$(( (n + cols - 1) / cols ))
font=""
for f in /System/Library/Fonts/Supplemental/Arial.ttf /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf; do [ -f "$f" ] && font="fontfile=$f:" && break; done
# time labels need ffmpeg built with drawtext (libfreetype); without it the sheets are unlabelled
if ffmpeg -hide_banner -filters 2>/dev/null | grep -q ' drawtext '; then
  label="drawtext=${font}text='%{pts\:hms}':x=6:y=6:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.6,"
else
  label=""; echo "note: this ffmpeg has no drawtext filter, so frames are not labelled (frame k is at k/fps s)"
fi
ffmpeg -nostdin -v error -y -t "$dur" -i "$v" -vf "fps=$fps,scale=$w:-2,${label}tile=${cols}x${rows}:padding=4:color=white" -frames:v 1 -q:v 4 "$out/$name.sheet.jpg"
ffmpeg -nostdin -v error -y -t 2.1 -i "$v" -vf "fps=2,scale=$w:-2,${label}tile=5x1:padding=4:color=white" -frames:v 1 -q:v 3 "$out/$name.first2s.jpg"
ffmpeg -nostdin -v error -y -ss 1.0 -i "$v" -frames:v 1 -q:v 3 "$out/$name.1s.jpg"
echo "$name: ${dur}s, $n frames, ${cols}x${rows} -> $out/$name.sheet.jpg"
