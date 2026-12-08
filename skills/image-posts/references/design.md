# Image post design notes

## Formats
| Use | Size |
|---|---|
| Feed post, portrait (most reach on phones) | 1080 x 1350 (4:5) |
| Feed post, square | 1080 x 1080 |
| Carousel slide (export a PDF of slides) | 1080 x 1350 each |
| Story or vertical | 1080 x 1920 |

Set `w` and `h` per shot in `post.json`; the brand's `format` is the default.

## Layouts that work
- **Statement:** one big line (100 to 130 px), one accent phrase, a single supporting visual, the URL small in the foot.
- **Product moment:** headline top left, the product (phone, browser card, dashboard card) large on the right or bottom, two or three chips that name what the screen shows.
- **Number:** one large number, a label under it, the source in the foot. The number must be real and sourced, or tagged "Sample data".
- **Before and after:** two cards, the same layout, one change. The eye should find the difference in a second.
- **Carousel:** slide 1 is the hook (it is the thumbnail), the last slide is the logo and the URL. One point per slide.

## Type
- Primary text at least the brand's `min_primary_px` (34 px by default), nothing below `min_secondary_px` (24 px). On a phone a 1080 px post shows at about a third of its size.
- Use `text-wrap: balance` on headlines. Break lines by meaning, not by width.
- At most two weights and one accent colour per post.

## Product screens
- Draw them in HTML from brand tokens (`screen.html`), at 2x phone resolution (780 x 1688 for the phone template). It stays sharp and every label is editable.
- Text on a screen can be smaller than the post minimum, but anything the viewer must read belongs in a chip or the headline, not on the phone.
- Use fictional data that looks real: plausible names, times and counts. Tag numbers "Sample data".

## Checks before posting
1. `shot.mjs` reports no copy problems (use `"strict": true`).
2. Look at the PNG at 100% (edges, overlaps, the phone screen) and at 25% (is the headline still readable, is there one clear focal point).
3. Nothing touches the frame edge unless it is meant to bleed.
4. The caption and the image do not repeat each other word for word.
