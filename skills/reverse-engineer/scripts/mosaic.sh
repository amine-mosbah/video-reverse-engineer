#!/usr/bin/env bash
# Screen many candidates at once: one tile per thumbnail (or per video's frame at 1 s), in list order.
#   mosaic.sh <ids.txt> <thumbs_dir> <out_dir> [cols=8] [rows=7]
# ids.txt has one id per line; the tile for <id> is <thumbs_dir>/<id>.jpg (or <id>.mp4, frame at 1 s).
# Tiles are unlabelled on purpose (judge the picture, not the brand); the order maps back to ids.txt.
set -euo pipefail
ids=${1:?ids.txt}; th=${2:?thumbs_dir}; out=${3:?out_dir}; cols=${4:-8}; rows=${5:-7}
tmp=$(mktemp -d); mkdir -p "$out"; i=0
while read -r id || [ -n "$id" ]; do
  [ -z "$id" ] && continue
  i=$((i+1)); n=$(printf %04d $i)
  if [ -f "$th/$id.jpg" ]; then src=(-i "$th/$id.jpg"); elif [ -f "$th/$id.mp4" ]; then src=(-ss 1 -i "$th/$id.mp4"); else src=(-f lavfi -i color=gray:s=240x135); fi
  ffmpeg -nostdin -v error -y "${src[@]}" -frames:v 1 -vf "scale=240:135:force_original_aspect_ratio=decrease,pad=240:135:(ow-iw)/2:(oh-ih)/2" "$tmp/$n.jpg"
done < "$ids"
ffmpeg -nostdin -v error -y -framerate 1 -pattern_type glob -i "$tmp/*.jpg" -vf "tile=${cols}x${rows}:padding=3" -q:v 4 "$out/mosaic_%02d.jpg"
rm -rf "$tmp"; ls "$out"/mosaic_*.jpg
