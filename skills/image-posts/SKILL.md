---
name: image-posts
description: Make branded still image posts (1080x1350 PNG by default) from HTML and CSS, with brand tokens injected from brand.json, a procedural 3D phone that shows any app screen, and an automatic copy check (banned characters and phrases, emoji, text too small or outside the frame). Use when asked for an image post, a still, a static social post, a poster, a product shot, or a carousel slide.
---

# Image posts

**Inputs:** a brand (`brand.json`), the post's copy, HTML pages for the post (and any screen it shows).
**Output:** `posts/<slug>/out/*.png`, plus copy problems printed (exit 2 with `"strict": true`).

## Setup (once)
```bash
cd skills/image-posts && npm ci
npx @puppeteer/browsers@3.3.1 install chrome-headless-shell@152.0.7977.54 --path ~/.cache/puppeteer   # if not done
```

## Make a post
```bash
python3 skills/image-posts/scripts/new_post.py my-post --brand brands/acme/brand.json   # copies templates/phone-post
# edit posts/my-post/post.html (the post) and screen.html (the app screen on the phone)
node skills/image-posts/scripts/shot.mjs posts/my-post/post.json
```
One page, no post file: `node scripts/shot.mjs page.html out.png --brand brand.json [--w 1080 --h 1080 --transparent]`.

## How a page gets the brand
Pages load from a local fake origin. Link `/_brand/brand.css` (fonts, `--paper`, `--ink`, `--accent` and the other colour tokens, `.logo.ink` and the other logo classes), then `/_kit/base.css` (type, chips, cards, texture). `window.__BRAND__` has the brand as JSON. three.js is at `/_lib/three.min.js`. Nothing is fetched from the internet: any other host is blocked.

A page that needs time (3D, images) sets `window.__wait = true` and later `window.__ready = true`.

## The 3D phone
`/_kit/phone.html` builds a phone from shapes (no model file) and puts any image on its screen. Render the screen first, then the phone with a transparent background, then the post that places it. Parameters go in the hash: `img`, `rx`, `ry`, `rz`, `size`, `x`, `y`, `fov`, `body`, `rim`. See `templates/phone-post/post.json`.

## Rules
- One idea per post. A headline you can read at thumbnail size, a product moment, the URL.
- Every number on screen is sourced in the caption or tagged "Sample data". Every person and company is fictional.
- The logo sits on the background, never in a box.
- The copy check catches characters and sizes; it cannot see overlaps. Look at the PNG at full size and at 25%.

More in `references/design.md`.
