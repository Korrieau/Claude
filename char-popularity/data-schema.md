# Data schema (v2, 2026-12-20)

What is recorded, per site, so every number can be traced back to how it was collected.

## 1. Standard monthly table: `data/standard/<site>.csv`
Built by `scripts/build_standard.py` from raw files. One row per site x sub-source x month x character
(DCinside: x work/gallery). Same columns for every site.

| Column | Meaning |
|---|---|
| site | danbooru, pixiv_ranking, nico, reddit, fourchan_a, fourchan_v, fourchan_vg, ehentai, dcinside |
| subsource | board, subreddit group, ranking type, gallery type |
| unit | character, or work (DCinside) |
| month | YYYY-MM |
| month_tz | UTC, except Pixiv (JST ranking day). Danbooru = upload date |
| rank | rank inside the site and month (by items, ties by score_sum) |
| character | Danbooru character tag (costume variants merged into the base character) |
| name_en / name_ja / name_ko | display names (character master; empty if unknown) |
| ip | work (Danbooru copyright, top parent) |
| ip_name_ko | Korean work name where known |
| media | anime, game, manga, vtuber, vocaloid, corporate, ... (empty = not yet classified) |
| ip_country | JP, CN, KR, US, ... |
| items | count of the site's unit that names the character (posts, ranked works, videos, galleries, ...) |
| share | items / sum of items within the reliable depth of that month (spec 4-2) |
| month_total | size of the whole month on the site, where the site gives it |
| score_sum | site score: Pixiv days in ranking, Niconico views, Reddit score, e-hentai originals (non-translated) |
| adult_items | adult part of items (Danbooru rating q/e; e-hentai all) |
| first_month_site | first month the character appears on this site and sub-source |
| depth / depth_ok | reliable depth of the site (90% of months have >= 5 items at that rank) / row inside it |
| method / method_version | how the number was made, and which version of the rules |
| flags | gap (site outage), query used (4chan), other notes |

## 2. Raw files: `data/raw/<site>/...` (not in git; snapshots in `data-archive/`)
| Site | Raw unit and fields kept |
|---|---|
| Danbooru | per post: id, upload time, rating, character/copyright tags (v1) |
| Pixiv ranking | per ranked work: rank, illust id, tags, title, user id, type, pages, views, ratings, yesterday rank, upload time |
| Niconico | per video: content id, views, comments, mylists, likes, tags, start time, length, genre, title |
| Reddit | per post: id, title, score, created time, comments, flair, nsfw |
| 4chan | per month: total posts, sample hours and posts, names found in the sample, exact counts per candidate with the query used |
| e-hentai | per gallery: gid, posted time, category, tags (character, parody, language, ...), title |
| DCinside | per gallery: type, name, first post date, list position and post number at every month boundary, monthly counts |

## 3. Collection logs: `data/logs/<site>.json`
Every run: start/end time (UTC), git commit of the scripts, arguments, number of requests.
Every event: blocks (status code, URL, attempt), network errors, empty pages. A collector that is blocked twice
stops with exit code 3 and resumes from its checkpoint on the next run.

## 4. Name recognition: `scripts/namematch.py`
- Dictionary: Danbooru character wiki names (127,255) + Japanese names. Used to recognise names only.
- Costume variants are merged into the base character (Danbooru implications).
- Work names are removed first. A name shared by several characters counts only when exactly one of their
  works is named in the same text; otherwise the unqualified main tag, if it exists.
- Single-word names without a work need 6+ letters. Unmatched top tags are written to `data/standard/_unmatched/`.

## 5. Work (IP) mapping: `data/raw/char_ip.json`
`scripts/fetch_char_ip.py`: character master first, then Danbooru related copyright tag for the rest.
