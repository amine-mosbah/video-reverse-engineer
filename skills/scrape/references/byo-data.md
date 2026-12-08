# Bring your own data

No Apify account? Export posts from any tool you already use (LinkedIn page analytics, a social
listening tool, a spreadsheet you keep by hand) and import the CSV.

```
python3 scripts/normalize.py csv my-export.csv --source "manual" --out data/posts.jsonl --append
```

Column names are matched case-insensitively. Only `url` is required; the more counts you give, the better the ranking.

| Field | Accepted column names |
|---|---|
| url | url, post_url, link, permalink |
| account | account, company, page, channel, handle |
| author | author, poster, name |
| date | date, posted_at, published, created_at (ISO dates) |
| media | media, type, format, media_type (`video`, `image`, `doc`, `text`) |
| likes | likes, reactions, like_count |
| comments | comments, comment_count |
| shares | shares, reposts, share_count |
| views | views, impressions, plays, view_count |
| account_followers | followers, account_followers, subscribers |
| text | text, caption, content, copy, body |
| video_url | video_url, video, media_url |
| duration_s | duration_s, duration, length_s |
| platform | platform, network |

**Local video files.** If you already have the reference videos (your own downloads or files a
client sent), skip `download.py`: put them in `data/videos/<vid>.mp4` and go straight to the
`reverse-engineer` skill.

A small example lives in `tests/fixtures/byo.csv` in the repository.
