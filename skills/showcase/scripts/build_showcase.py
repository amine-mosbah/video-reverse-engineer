#!/usr/bin/env python3
"""Build a self-contained showcase page for finished videos and image posts, from a manifest.

  python3 build_showcase.py showcase/manifest.json [--out showcase/site] [--zip] [--strict]

The manifest (paths are relative to the manifest file):
  {
    "title": "Acme social pack",
    "intro": "One line about what is here.",
    "brand": "../brands/acme/brand.json",
    "items": [
      {"type": "video", "title": "Plan my week", "file": "../productions/acme-week/renders/acme-week.mp4",
       "qa": "../productions/acme-week/qa/qa.json", "poster_t": 12.8,
       "caption": "The post text that goes with it.", "notes": "Music only, 17 s."},
      {"type": "image", "title": "Planned before Monday", "file": "../posts/acme-focus/out/post.png",
       "caption": "..."}
    ]
  }

Writes <out>/index.html and copies every file into <out>/media/ (video posters are made with ffmpeg),
plus the brand's fonts and logo, so the folder works offline, from a USB stick or any static host.
--zip also writes <out>.zip. Missing files show as "not rendered yet" cards; --strict fails instead.
The page loads nothing from the internet.
"""
import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height",
                        "-of", "json", path], capture_output=True, text=True)
    if r.returncode:
        return {}
    d = json.loads(r.stdout)
    st = next((s for s in d.get("streams", []) if s.get("width")), {})
    return {"duration": float(d.get("format", {}).get("duration", 0) or 0), "width": st.get("width"), "height": st.get("height")}


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "item"


def esc(s):
    return html.escape(str(s or ""), quote=True)


CSS = """
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: var(--font-body); background: var(--paper); color: var(--ink); -webkit-font-smoothing: antialiased; }
header { max-width: 1200px; margin: 0 auto; padding: 48px 24px 24px; display: flex; flex-direction: column; gap: 18px; }
header .logo { height: 40px; width: 180px; background: left center / contain no-repeat; }
h1 { font-family: var(--font-display); font-size: clamp(32px, 5vw, 56px); letter-spacing: -0.03em; line-height: 1.05; }
header p { color: var(--muted); font-size: 18px; max-width: 60ch; }
main { max-width: 1200px; margin: 0 auto; padding: 12px 24px 80px; display: grid; gap: 24px;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); }
.card { background: #fff; border-radius: 18px; overflow: hidden; box-shadow: 0 1px 2px rgba(0,0,0,.06), 0 12px 32px rgba(0,0,0,.08);
  display: flex; flex-direction: column; }
.card button.open { all: unset; cursor: pointer; display: block; position: relative; aspect-ratio: 4 / 5; background: var(--line); }
.card button.open:focus-visible { outline: 3px solid var(--accent); outline-offset: -3px; }
.card img.thumb { width: 100%; height: 100%; object-fit: cover; display: block; }
.badge { position: absolute; left: 12px; top: 12px; padding: 4px 10px; border-radius: 999px; font-size: 12px; font-weight: 600;
  letter-spacing: .06em; text-transform: uppercase; background: rgba(255,255,255,.92); color: var(--ink); }
.play { position: absolute; inset: 0; margin: auto; width: 64px; height: 64px; border-radius: 50%; background: rgba(0,0,0,.55); }
.play::after { content: ""; position: absolute; left: 26px; top: 20px; border-left: 20px solid #fff; border-top: 12px solid transparent; border-bottom: 12px solid transparent; }
.meta { padding: 16px 18px 18px; display: flex; flex-direction: column; gap: 6px; }
.meta h2 { font-size: 18px; letter-spacing: -0.01em; }
.meta .sub { font-size: 14px; color: var(--muted); }
.qa { display: inline-block; margin-left: 6px; padding: 1px 8px; border-radius: 999px; font-size: 12px; font-weight: 600; }
.qa.pass { background: var(--ok-soft); color: var(--ok); } .qa.fail { background: var(--accent-soft); color: var(--accent); }
.missing { display: flex; align-items: center; justify-content: center; height: 100%; color: var(--muted); font-size: 15px; }
dialog { border: 0; border-radius: 20px; padding: 0; width: min(1100px, 94vw); max-height: 94vh; background: #fff; color: var(--ink); }
dialog::backdrop { background: rgba(10, 12, 20, .72); }
.view { display: grid; grid-template-columns: minmax(0, 1.2fr) minmax(0, 1fr); }
.view .media { background: var(--night); display: flex; align-items: center; justify-content: center; }
.view .media video, .view .media img { max-width: 100%; max-height: 88vh; display: block; }
.view .side { padding: 24px; display: flex; flex-direction: column; gap: 14px; overflow: auto; max-height: 88vh; }
.view h2 { font-size: 22px; letter-spacing: -0.02em; }
.caption { white-space: pre-wrap; font-size: 15px; line-height: 1.5; background: var(--paper); border-radius: 12px; padding: 14px; }
.notes { font-size: 14px; color: var(--muted); white-space: pre-wrap; }
.row { display: flex; gap: 10px; flex-wrap: wrap; }
.btn { appearance: none; border: 0; cursor: pointer; text-decoration: none; display: inline-flex; align-items: center; height: 40px; padding: 0 16px;
  border-radius: 999px; font: 600 14px var(--font-body); background: var(--ink); color: var(--paper); }
.btn.ghost { background: var(--line); color: var(--ink); }
@media (max-width: 760px) { .view { grid-template-columns: 1fr; } .view .side { max-height: none; } }
"""

JS = """
const items = JSON.parse(document.getElementById('data').textContent);
const dlg = document.getElementById('viewer');
function open(i) {
  const it = items[i], m = dlg.querySelector('.media'), s = dlg.querySelector('.side');
  m.innerHTML = it.type === 'video'
    ? `<video src="${it.src}" poster="${it.poster || ''}" controls playsinline autoplay></video>`
    : `<img src="${it.src}" alt="">`;
  s.querySelector('h2').textContent = it.title;
  s.querySelector('.sub').textContent = it.sub;
  const cap = s.querySelector('.caption'); cap.textContent = it.caption || ''; cap.hidden = !it.caption;
  const no = s.querySelector('.notes'); no.textContent = it.notes || ''; no.hidden = !it.notes;
  const dl = s.querySelector('a.dl'); dl.href = it.src; dl.setAttribute('download', it.download);
  s.querySelector('button.copy').hidden = !it.caption;
  dlg.showModal();
}
document.querySelectorAll('button.open[data-i]').forEach((b) => b.addEventListener('click', () => open(+b.dataset.i)));
dlg.querySelector('button.close').addEventListener('click', () => dlg.close());
dlg.addEventListener('close', () => { dlg.querySelector('.media').innerHTML = ''; });
dlg.addEventListener('click', (e) => { if (e.target === dlg) dlg.close(); });
dlg.querySelector('button.copy').addEventListener('click', async (e) => {
  try { await navigator.clipboard.writeText(dlg.querySelector('.caption').textContent); e.target.textContent = 'Copied'; }
  catch { e.target.textContent = 'Select the text to copy'; }
  setTimeout(() => { e.target.textContent = 'Copy caption'; }, 1500);
});
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("manifest")
    ap.add_argument("--out")
    ap.add_argument("--zip", action="store_true")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    mpath = os.path.abspath(a.manifest)
    base = os.path.dirname(mpath)
    man = json.load(open(mpath))
    out = os.path.abspath(a.out or os.path.join(base, "site"))
    media = os.path.join(out, "media")
    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(media)

    brand, bdir = {}, None
    if man.get("brand"):
        bp = os.path.normpath(os.path.join(base, man["brand"]))
        brand, bdir = json.load(open(bp)), os.path.dirname(bp)
    colors = {"paper": "#F7F7F5", "ink": "#111111", "muted": "#666666", "line": "#E6E6E6", "accent": "#E4572E",
              "accent_soft": "#FBE3DA", "night": "#0E0E12", "ok": "#1F9D63", "ok_soft": "#DDF3E7"}
    colors.update(brand.get("colors", {}))
    font_css, fam = "", "system-ui, sans-serif"
    if bdir and brand.get("fonts"):
        f = brand["fonts"]["body"]
        shutil.copy(os.path.join(bdir, f["file"]), media)
        if brand["fonts"].get("license"):  # fonts usually travel with their licence (OFL does)
            shutil.copy(os.path.join(bdir, brand["fonts"]["license"]), os.path.join(media, "FONT-LICENSE.txt"))
        font_css = f'@font-face {{ font-family: "{f["family"]}"; src: url("media/{os.path.basename(f["file"])}"); font-weight: {f.get("weight", "100 900")}; }}'
        fam = f'"{f["family"]}", system-ui, sans-serif'
    logo_css = ""
    if bdir and brand.get("logo", {}).get("ink"):
        shutil.copy(os.path.join(bdir, brand["logo"]["ink"]), os.path.join(media, "logo.svg"))
        logo_css = 'header .logo { background-image: url("media/logo.svg"); }'
    tokens = " ".join(f"--{k.replace('_', '-')}: {v};" for k, v in colors.items())
    root_css = f"{font_css}\n:root {{ {tokens} --font-display: {fam}; --font-body: {fam}; }}"

    cards, data, missing = [], [], 0
    used = set()
    for i, it in enumerate(man.get("items", [])):
        kind = it.get("type", "image")
        src = os.path.normpath(os.path.join(base, it["file"]))
        name = slug(it.get("title", os.path.basename(src)))
        while name in used:
            name += "-2"
        used.add(name)
        ext = os.path.splitext(src)[1].lower()
        sub_bits = []
        qa_html = ""
        if it.get("qa") and os.path.exists(os.path.join(base, it["qa"])):
            v = json.load(open(os.path.join(base, it["qa"]))).get("verdict", "")
            if v:
                qa_html = f'<span class="qa {"pass" if v == "PASS" else "fail"}">QA {esc(v)}</span>'
        if not os.path.exists(src):
            missing += 1
            print(f"missing: {os.path.relpath(src)}")
            cards.append(f'<article class="card"><div class="open" style="aspect-ratio:4/5;background:var(--line)"><div class="missing">Not rendered yet</div></div>'
                         f'<div class="meta"><h2>{esc(it.get("title"))}</h2><div class="sub">{esc(kind)}, missing file</div></div></article>')
            continue
        dst = f"media/{name}{ext}"
        shutil.copy(src, os.path.join(out, dst))
        entry = {"type": kind, "title": it.get("title", name), "src": dst, "download": f"{name}{ext}",
                 "caption": it.get("caption", ""), "notes": it.get("notes", "")}
        if kind == "video":
            info = probe(src)
            t = it.get("poster_t", round(info.get("duration", 2) * 0.4, 2))
            poster = f"media/{name}.jpg"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", src, "-frames:v", "1", "-vf", "scale=720:-2",
                            "-q:v", "3", os.path.join(out, poster)], check=True)
            entry["poster"] = poster
            thumb = poster
            if info.get("width"):
                sub_bits.append(f'{info["width"]}x{info["height"]}')
            if info.get("duration"):
                sub_bits.append(f'{info["duration"]:.1f} s')
        else:
            thumb = dst
            info = probe(src)
            if info.get("width"):
                sub_bits.append(f'{info["width"]}x{info["height"]}')
        entry["sub"] = ", ".join([kind] + sub_bits)
        data.append(entry)
        j = len(data) - 1
        play = '<span class="play" aria-hidden="true"></span>' if kind == "video" else ""
        cards.append(
            f'<article class="card"><button class="open" data-i="{j}" aria-label="Open {esc(entry["title"])}">'
            f'<img class="thumb" src="{thumb}" alt="" loading="lazy"><span class="badge">{esc(kind)}</span>{play}</button>'
            f'<div class="meta"><h2>{esc(entry["title"])}</h2><div class="sub">{esc(entry["sub"])}{qa_html}</div></div></article>')

    if missing and a.strict:
        sys.exit(f"{missing} item(s) missing")
    title = man.get("title", "Showcase")
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<style>{root_css}
{CSS}
{logo_css}</style></head>
<body>
<header>{'<div class="logo" role="img" aria-label="' + esc(brand.get("name", "")) + '"></div>' if logo_css else ''}
<h1>{esc(title)}</h1>{f'<p>{esc(man["intro"])}</p>' if man.get("intro") else ''}</header>
<main>
{chr(10).join(cards)}
</main>
<dialog id="viewer"><div class="view"><div class="media"></div><div class="side">
<h2></h2><div class="sub" style="color:var(--muted);font-size:14px"></div>
<div class="caption"></div><div class="notes"></div>
<div class="row"><a class="btn dl" href="#" download>Download</a><button class="btn ghost copy">Copy caption</button><button class="btn ghost close">Close</button></div>
</div></div></dialog>
<script type="application/json" id="data">{json.dumps(data, ensure_ascii=False).replace("</", "<\\/")}</script>
<script>{JS}</script>
</body></html>
"""
    open(os.path.join(out, "index.html"), "w").write(page)
    print(f"wrote {os.path.relpath(os.path.join(out, 'index.html'))} ({len(data)} items, {missing} missing)")
    if a.zip:
        zp = out.rstrip("/") + ".zip"
        with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
            for d, _, files in os.walk(out):
                for f in files:
                    p = os.path.join(d, f)
                    z.write(p, os.path.relpath(p, os.path.dirname(out)))
        print(f"wrote {os.path.relpath(zp)}")


if __name__ == "__main__":
    main()
