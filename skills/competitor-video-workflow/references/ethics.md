# Ethics and legal notes

This toolkit is for learning from other people's work, not for taking it. Read this before step 1.

## Study formats, never copy assets
- **What you may borrow:** structure (hook, turn, proof, end card), pacing, shot length, the kind of motion, the role of sound, packaging patterns (caption length, first line, format). These are ideas and conventions, and nobody owns them.
- **What you must not reuse:** footage, frames, screenshots, music, voice, sound effects, logos, characters, illustrations, fonts you have no licence for, or copy (headlines, captions, scripts). Write your own and make your own.
- If a viewer who knows the reference would say "that is their video with a new logo", it is too close. Change the story, the product moment and the look, and keep only the lesson.

## Keep other people's content local
- Scraped data, downloaded videos, frames, contact sheets, transcripts and captions stay in `data/` and `work/`, which git ignores. Do not commit, publish or share them.
- Delete downloaded videos when the analysis is done (`download.py --purge`).
- A breakdown you share (inside your team) describes a reference in your own words and links to the public post. It does not embed the footage.

## People and companies in your videos
- Every person, company, email address and phone number on screen is fictional, or you have written permission. Use placeholder domains such as `example.com`.
- Never put a real person's name or face in a scenario they did not agree to, and never imply a real company was involved in something (a breach, a fraud, a bad review).
- Numbers on screen are sourced (say where in the caption) or tagged "Sample data".
- Synthetic voices: use stock voices from your provider's library or a voice you own. Never clone a real person's voice without their written consent.

## Platform terms and privacy
- Respect each platform's terms of service and robots rules. Scrape only public posts, at modest volume, through providers that operate within those terms, and only what you need (no private profiles, no messages, no personal data beyond the public post and its counts).
- Personal data in comments and reactions is still personal data. Leave `scrapeComments` and `scrapeReactions` off unless you need them, and do not store commenter identities.
- If you work in the EU or UK, your scraping and storage must have a lawful basis under GDPR; keep the data minimal and delete it when you are done.
- Downloading videos with yt-dlp may be against a platform's terms even for public videos. Use it for private analysis only, and prefer the platform's own download or embed when you can.

## Licences of what you make
- The coded score, the templates and your HTML are yours. Generated voice and sound effects follow your provider's plan terms; check commercial use rights on the plan you pay for.
- Fonts: ship only fonts whose licence allows it (the demo uses Geist under the SIL Open Font License).

This is not legal advice. When in doubt, ask a lawyer who knows your market.
