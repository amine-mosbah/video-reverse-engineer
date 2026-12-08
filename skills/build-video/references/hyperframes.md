# HyperFrames notes

HyperFrames (Apache 2.0) renders an HTML page to video by seeking it frame by frame in headless Chrome. Version pinned in `scripts/hf.sh` (0.10.10). Docs: https://github.com/heygen-com/hyperframes

## The contract
- A root element with `data-composition-id="main"` and the film size.
- Scenes are `.clip` elements with `data-start` and `data-duration` (seconds). A clip exists only inside its window.
- One paused GSAP timeline registered as `window.__timelines["main"] = tl`. HyperFrames seeks it; never call `tl.play()`.
- Audio: an `<audio>` element pointing at `assets/mix.wav` with `data-start="0"`.
- Anything that is not GSAP (three.js, canvas) draws in a listener: `window.addEventListener("hf-seek", e => draw(e.detail.time))`.
- Slow setup (font loading, SVG parsing, WebGL) registers a promise in `window.__hf.buildReady["name"]` so the first frame waits for it.

## Determinism
- No `requestAnimationFrame`, `setTimeout`, `setInterval`, `Date.now()`, `performance.now()` or `Math.random()`. Use a seeded generator if you need noise.
- Do not set a CSS `transform` on an element that GSAP also transforms; GSAP owns it. Wrap it in a parent instead.
- Fonts come from local files (`@font-face` from the brand), never a web font CDN.

## The 3D logo (end card)
The brand SVG (`brand.json` `logo3d.svg`) is loaded with three.js `SVGLoader` and extruded with `ExtrudeGeometry`.
- Faces use a flat material with `toneMapped: false` and colours converted with `convertSRGBToLinear()`, so the front reads as the exact brand colour; only the sides are lit (`RoomEnvironment` reflections, a rim colour).
- The turn starts no more than `max_yaw_deg` (34 degrees by default) off axis and settles flat, so the logo is legible for its whole entrance. No box or plate behind it.
- On a dark background use `face_dark`.

## Checks before a full render
```bash
cd productions/<slug>/film
../../../skills/build-video/scripts/hf.sh check --json        # clipped or overlapping text, contrast, tiny text
../../../skills/build-video/scripts/hf.sh snapshot --at 0,2.5,6,10 --no-end -o ../qa/snap
```
`check` reports layout at every clip boundary. Expect a few informational items; fix anything about clipped text, overlap or contrast below AA.

## Common failures
| Symptom | Cause |
|---|---|
| Blank or black frames | an exception during setup (open the page in Chrome and read the console), or a clip window that ends early |
| Text cut off at the bottom of a box | line height times lines exceeds a fixed height; let the box grow or measure it |
| Logo washed out or too dark | sRGB colours not converted, or tone mapping on the face material |
| Jitter in 3D | drawing from a clock other than `e.detail.time` |
| Audio ends before the picture | the mix was not padded to `cues.duration` (mix.py does it; check `av-length` in QA) |
