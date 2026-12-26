# Source probe briefs (access test only)

Each regional thread runs on Haiku in the `char-popularity` cloud environment (full network).
Repo: Korrieau/Claude, branch `claude/lucid-fermat-skiyfg`, folder `char-popularity/`.

## Rules for every probe thread
- Access test only. Do NOT start any collector. Do NOT run `scripts/start_all.sh` or `scripts/status.sh` (they relaunch collectors).
- No login, no API keys. Normal browser User-Agent. At most ~5 requests per site, 2+ seconds apart. Stop at the first sign of a block (403, captcha, Cloudflare page).
- Test month samples: 2015-01, 2020-01, 2026-11 (oldest / middle / newest).
- Write results only to `char-popularity/probes/<region>.md` on the branch above, then commit and push. Touch nothing else.
- Report back in Korean, short.

## What to answer per site
| Field | Meaning |
|---|---|
| status | works / partly / blocked |
| unit | what can be counted (posts, works, videos, search rank, ...) and whether a character can be identified (tag field vs. free-text title) |
| own ranking | can we list "this site's top characters for month X" without giving candidate names? how |
| oldest month | earliest month with usable data |
| volume | rough items per month |
| cost | rough requests needed for 144 months (2014-12 .. 2026-11) |
| risks | rate limits, bot blocks, missing periods, name-matching noise |

## Region 1: English
- 4chan archives: desuarchive.org (/a/), arch.b4k.dev (/v/, /vg/), warosu.org (/jp/). FoolFuuka API `/_/api/chan/search/?boards=..&start=..&end=..`. Can we page through all posts of a month, or only search by text?
- DeviantArt: browse/search by tag with date ordering; can a month's fan art be listed?
- Tumblr: public tag pages with `before=` timestamps.
- rule34.xxx: `index.php?page=dapi&s=post&q=index` with tags and date; character tag type available? Monthly totals?
- Reddit: list more subreddits beyond r/awwnime, r/AnimeART, r/Animewallpaper that have character flair or titles (e.g. game subs), and check the archive source used before.

## Region 2: Japan
- Pixiv novel daily ranking (`ranking.php?mode=daily&content=novel` style, past dates): tags available?
- 5ch past logs: thread titles per board with dates (anime/game character boards).
- Booth: item IDs sequential? item pages show date + tags? search by tag with date?
- Skeb: public works with dates and character info?
- Comic Market: circle counts per work per event (which source, which events available).

## Region 3: China
- Bilibili 周刊哔哩哔哩排行榜 (2010~ weekly) and 每周必看 (`api.bilibili.com/x/web-interface/popular/series/list` / `.../series/one?number=N`): are past issues' video lists (title, tags, BV) retrievable?
- NGA: thread lists of game boards with dates; thread IDs sequential?
- Baidu Tieba: per-bar post counts over time? sequential post IDs?
- Bangumi (bgm.tv / api.bgm.tv): character pages and comment timestamps; can monthly comment counts per character be built?
- Lofter: tag pages without login?

## Region 4: Korea
- DCinside: subculture galleries (major + minor). Post numbers sequential per gallery? Old post pages readable (title + date)? Can a month's titles be sampled?
- Ruliweb: game/anime boards, post IDs and dates, old pages readable?
- Inven: same checks.

## Region 5: Search + other
- Google Trends: category "Anime & Manga" related/top queries per month (2015-01 .. 2026-11), geo KR/JP/US/TW/worldwide, web and YouTube. How many items per month, rate limits.
- VocaDB API: songs per voicebank per month (no key).
- MyFigureCollection: figures by character with release dates.
- e-hentai: gallery list with posted dates without login; `api.e-hentai.org/api.php` gdata for tags; is the metadata dump (see github.com/ccloli/e-hentai-db) available, size and date.
