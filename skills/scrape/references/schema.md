# posts.jsonl schema

One JSON object per line. Every field is present; unknown values are `null`.

| Field | Type | Meaning |
|---|---|---|
| `id` | string | Unique id with a source prefix: `li:<urn>`, `yt:<videoId>`, `csv:<file>:<row>` |
| `platform` | string | `linkedin`, `youtube`, `instagram`, `tiktok`, `other` |
| `source` | string | Your label for the run: `competitor page`, `competitor person`, `video search`, `inspiration`, `manual` |
| `account` | string | The account the post belongs to (page slug, channel name, handle). Lift is computed per account |
| `account_followers` | int | Followers or subscribers on the scrape date, own posts only |
| `author`, `author_type`, `author_headline` | string | Who posted (`company`, `profile`, `channel`) |
| `is_repost` | bool | A repost is credited to the original author and left out of the account's baseline |
| `date` | `YYYY-MM-DD` | Post date |
| `url` | string | Public post URL |
| `media` | string | `video`, `short`, `image`, `doc`, `text` |
| `video_url`, `thumb_url` | string | Media URLs as returned by the source (often signed and short lived) |
| `duration_s`, `width`, `height` | number | When known |
| `likes`, `comments`, `shares`, `views` | int | Counts on the scrape date (`likes` holds reactions on LinkedIn) |
| `text` | string | The full caption or title plus description, line breaks kept |
| `query` | string | The search or target URL that found it |
| `metadata` | string | `apify`, `full`, `flat` (YouTube listing only: views but no likes or date), `byo` |

## Raw shapes the normaliser understands
- **Apify LinkedIn posts** (`harvestapi` post actors): `type`, `id`, `linkedinUrl`, `content`, `author{name,type,universalName,publicIdentifier,info}`, `postedAt{date}`, `postVideo{videoUrl,thumbnailUrl}`, `postImages[]`, `document`, `engagement{likes,comments,shares}`, `repostedBy`, `query{targetUrl|search}`.
- **Apify LinkedIn companies**: `linkedinUrl`, `followerCount`.
- **yt-dlp**: flat listings (`-J --flat-playlist`: `entries[]{id,title,view_count,duration}`, `channel`, `channel_follower_count`) and full metadata (`-J`: `view_count`, `like_count`, `comment_count`, `upload_date`, `width`, `height`, `description`).
- **CSV**: see `byo-data.md`.
