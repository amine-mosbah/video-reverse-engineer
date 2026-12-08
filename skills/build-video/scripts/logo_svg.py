#!/usr/bin/env python3
"""Turn a logo into clean SVG paths that three.js can extrude (SVGLoader + ExtrudeGeometry).

A logo for 3D needs filled paths only: no <text>, no strokes, no masks, no gradients. This script
takes a mark (one or more SVG path "d" strings drawn in a 100 x 100 box) and a wordmark (text set in
a font file and converted to outlines), lays them out, and writes one SVG per colour.

  python3 logo_svg.py --mark mark.txt --text ACME --font fonts/Geist-Bold.ttf \
      --out-dir brands/acme --colors ink=#0F1222 light=#FFFFFF accent=#FF5B2E

  mark.txt holds one path "d" per line (lines starting with # are ignored).
  Writes logo-<name>.svg for each colour and mark-<name>.svg (the mark alone).

Requires fontTools (pip install "fonttools==4.60.1"). If you already have a vector logo, you do not
need this script: make sure it is filled paths only (outline strokes and text in your editor).
"""
import argparse
import os

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont


def wordmark(text, font, x0, baseline, cap_h, track):
    f = TTFont(font)
    gs, cmap = f.getGlyphSet(), f.getBestCmap()
    upm = f["head"].unitsPerEm
    cap = getattr(f["OS/2"], "sCapHeight", 0) or int(upm * 0.7)
    s = cap_h / cap
    x, paths = 0.0, []
    for ch in text:
        if ch == " ":
            x += upm * 0.28 + track * upm
            continue
        name = cmap[ord(ch)]
        pen = SVGPathPen(gs)
        gs[name].draw(TransformPen(pen, (s, 0, 0, -s, x0 + x * s, baseline)))  # font units -> SVG, y flipped
        paths.append(pen.getCommands())
        x += gs[name].width + track * upm
    width = (x - track * upm) * s
    return " ".join(paths), width


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mark", required=True, help="text file with one SVG path d per line, drawn in a 100x100 box")
    ap.add_argument("--text", required=True, help="wordmark text")
    ap.add_argument("--font", required=True, help="TTF/OTF for the wordmark")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--colors", nargs="+", default=["ink=#111111", "light=#FFFFFF"], help="name=#hex pairs")
    ap.add_argument("--cap", type=float, default=58, help="wordmark cap height in mark units (mark box is 100)")
    ap.add_argument("--gap", type=float, default=26, help="space between mark and wordmark")
    ap.add_argument("--track", type=float, default=0.02, help="letter spacing in em")
    a = ap.parse_args()

    mark_paths = [l.strip() for l in open(a.mark) if l.strip() and not l.startswith("#")]
    baseline = 50 + a.cap / 2  # wordmark centred on the mark's middle
    wm, w = wordmark(a.text, a.font, 100 + a.gap, baseline, a.cap, a.track)
    total_w = 100 + a.gap + w
    os.makedirs(a.out_dir, exist_ok=True)
    for pair in a.colors:
        name, fill = pair.split("=")
        body = "".join(f'<path class="mark" d="{d}"/>' for d in mark_paths)
        logo = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -4 {total_w + 8:.1f} 108">'
                f'<g fill="{fill}" fill-rule="evenodd">{body}<path class="word" d="{wm}"/></g></svg>\n')
        mark = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -4 108 108">'
                f'<g fill="{fill}" fill-rule="evenodd">{body}</g></svg>\n')
        open(os.path.join(a.out_dir, f"logo-{name}.svg"), "w").write(logo)
        open(os.path.join(a.out_dir, f"mark-{name}.svg"), "w").write(mark)
        print("wrote", f"logo-{name}.svg", f"mark-{name}.svg")


if __name__ == "__main__":
    main()
