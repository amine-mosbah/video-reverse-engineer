# Quality rubric

One rubric, used twice: to rank reference posts, and to score your own videos before they ship.
It has three parts: an engagement score (published posts only), hard gates (your own videos only),
and a craft score (both).

## Part A. Engagement score (published posts)

1. **Weighted engagement** `E = reactions + 2 x comments + 3 x reposts`.
2. **Rate per 1,000 followers** `R = E / followers x 1000`, using the poster's own follower count.
3. **Lift** `L = E / median E of that account's posts in the same window` (views instead of E where the platform exposes views). It compares a post with what the account normally gets, which controls for follower quality, paid boosting and posting volume better than R alone.
4. **Engagement score** = mean of the post's percentile on R across the library and on L within its account (0 to 100).

Rules:
- Ignore posts younger than 7 days.
- Credit a repost to the original author.
- Tag posts whose engagement comes from outside the content (hiring, funding, awards, analyst reports, certifications, events, rebrands) and rank them separately.
- Known limit: follower counts are taken on the scrape date.

## Part B. Hard gates (your own videos)

If any gate fails, the version is out, whatever its craft score.

| # | Gate | Check |
|---|---|---|
| G1 | **Claims.** Every product claim is on your approved claims list. | List each claim in the script with its source |
| G2 | **No real company, brand or person** in a staged scene (a fake email, a call, a dashboard). Fictional names only. No implied endorsement. | Read the script, inspect frames |
| G3 | **Consent.** Any real person's likeness or voice has written consent on file. | Consent file path |
| G4 | **Copy rules** from `brand.json` (banned characters and phrases, tone). | `qa` skill copy lint plus a read |
| G5 | **On-screen text is exactly as written.** No garbled generated text anywhere in frame. | Frames against the script (OCR or by eye) |
| G6 | **Technical.** H.264/AAC MP4, constant frame rate, the target size, loudness about -14 LUFS, true peak at or below -1 dBTP, burned-in captions for every spoken line. | `qa` skill |
| G7 | **A human has watched and listened.** Automatic checks are not listening. | A named person's tick |

## Part C. Craft score (0 to 5 per criterion, weighted to 100)

| # | Criterion | Weight | 5 looks like | 1 looks like |
|---|---|---|---|---|
| 1 | **Hook: first 2 seconds, sound off** | 15 | A concrete situation or question the buyer recognises, readable in under 2 s, movement from frame 1 | A logo, a title card or a slow fade |
| 2 | **Retention structure** | 15 | Something changes every 2 to 4 s. One open question set up early and paid off late. No dead air. | Flat pacing, or the point given away at 0:05 |
| 3 | **Clarity of the idea** | 15 | After one view you can say in one sentence what happened and what the product does. One idea. Shown, not told. | Several ideas, abstract claims |
| 4 | **Works muted** | 10 | Captions burned in, readable on a phone (text height about 4% of frame or more), at most 3 words per second to read, good contrast | Meaning depends on the voice |
| 5 | **Credibility and specificity** | 10 | A specific, realistic scenario. Calm tone. Proof by demonstration. | Generic claims, fear, cliches |
| 6 | **Craft** | 10 | Clean eased motion, no artefacts, levelled audio, natural voice at 1.7 to 2.2 words per second | Glitches, rushed or robotic voice |
| 7 | **Audience fit** | 10 | Speaks to the buyer's actual job | Written for the wrong person |
| 8 | **Distinctiveness** | 5 | Could only be this brand | Interchangeable with any vendor |
| 9 | **Brand consistency** | 5 | Palette, type, logo and end card recognisable as one series | Off brand |
| 10 | **Packaging** | 5 | First frame works as a thumbnail. The caption's first line earns the "see more". One soft next step. | No caption plan, or a hard sell |

**Craft score** = sum of (score / 5 x weight). Every score needs evidence (a timestamp, a frame or a quote); a score without evidence counts as 2. For reference posts, gates G1 to G7 do not apply, and criterion 9 means consistency with their own brand.

## Part D. Library score

`library score = 0.5 x engagement score + 0.5 x craft score` for video posts. Engagement on most B2B accounts is small and noisy; craft alone would be your taste. Together they keep each other honest. If they disagree a lot, say so.

## Part E. Evaluating your own versions

1. Inputs: the MP4, a 1 to 2 fps contact sheet, full frames from 0 to 2 s, the script, captions, the claims list, and the reference breakdowns.
2. Two independent evaluators per version (for example two different model families, or a model and a person). Neither sees the other's scores.
3. Each scores C1 to C10 with evidence, checks G1 to G6, names the closest reference and the single biggest gap to it, and gives at most 3 ranked fixes.
4. If they differ by 2 or more on a criterion, a third pass looks at that criterion only.
5. Ready to show: all gates pass except G7, craft score 75 or more, and nothing below 3 on hook, clarity or works muted.
6. Calibrate first: score 5 reference videos whose engagement you know. If the ranking does not roughly match engagement, fix the rubric before trusting it.
7. After posting, record your own posts' counts at 48 hours and 7 days, and after about 10 posts compare them with the craft scores and adjust the weights.
