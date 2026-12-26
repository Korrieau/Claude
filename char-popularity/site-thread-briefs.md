# Per-site thread briefs (stage 2: proper access test, then collection plan)

Environment: Char-popularity (full network). Repo Korrieau/Claude. Base branch `claude/lucid-fermat-skiyfg`.
Write only to `char-popularity/sites/<site>/` (notes.md, small sample files). Push to your own thread branch; the main spec thread merges.

## Shared rules
- No collector runs. Never run `scripts/start_all.sh`, `scripts/status.sh`, `scripts/supervise.sh`.
- No login, no API keys. Browser User-Agent. 2+ s between requests. First 403/429/captcha/-352: stop that endpoint, note it, do not retry in this run.
- Max ~60 requests per site in this stage. This stage answers questions; it does not collect 144 months.
- Read `research-spec.md` (sections 1-2) first. Goal: each site's OWN monthly top characters, 2014-12..2026-11, without feeding candidate names.
- Character names: map to Danbooru names using `data/` dictionary (restore: `mkdir -p data && tar -xJf data-archive/raw-snapshot.tar.xz -C data`; file `data/raw/danbooru_char_names_all.json`).
- Deliver in notes.md, in Korean, short:
  1. Works or not, with the exact endpoint
  2. Unit counted and how a character is identified (tag field vs title text)
  3. Real samples for 2015-01, 2020-01, 2026-11: item count for the month and top 10 characters if possible
  4. Requests and hours needed for all 144 months at a safe rate
  5. Risks (blocks, gaps, name noise) and a proposed collection method
- Reply to the person with a 5-line summary, then message the main spec thread.

## Sites
| Thread | Model | Endpoint / starting point | Key question |
|---|---|---|---|
| 4chan /a/ | Haiku | desuarchive.org FoolFuuka API (web pages blocked) | API caps 3k-5k results per query: what time slice gets a full month? Is the board filter really applied to totals? |
| 4chan /v/ /vg/ | Haiku | arch.b4k.dev FoolFuuka API | Same, plus oldest month per board |
| Pixiv novel ranking | Haiku | daily novel ranking pages (same pattern as existing `scripts/pixiv_ranking.py`) | Tags per work available (JSON `format=json` or per-work ajax)? |
| e-hentai | Haiku | gallery list + `api.e-hentai.org/api.php` gdata; metadata dump (github ccloli/e-hentai-db) | Monthly totals by character tag; dump size and coverage |
| DeviantArt | Haiku | tag browse pages / RSS (backend.deviantart.com/rss.xml) | Can one month's fan art be listed with dates and character tags? |
| Bilibili | Sonnet | 每周必看 `popular/series/one` (got -352), existing cookie flow in `scripts/count_sources.py` | Get each weekly issue's video list (titles, tags) without login; 2019-03~. Also older 周刊哔哩哔哩排行榜 lists |
| DCinside | Sonnet | subculture galleries list pages, post numbers | Post numbers are sequential: find month boundaries by number, sample titles, count character names |
| Booth | Sonnet | item IDs (sequential?), item JSON (`/items/<id>.json`) | Published date + tags per item? Monthly sample by ID range |
| Google Trends | Sonnet | existing `scripts/trends.py`, `trends_ladder.py` | Start after 24 h cooldown (got 429). Category "Anime & Manga" top/rising queries per month, KR/JP/US/TW, web+YouTube |

## On hold (decide after the above)
- Ruliweb, Inven: no month filter found; check after DCinside method works
- Comic Market: find circle-count-by-work source (catalog / news tables); IP level only
- Lofter: 302 redirect, likely app-only

## Dropped
- By the person: VocaDB, Bangumi, 5ch
- Blocked in stage 1:
NGA (login), Baidu Tieba (captcha), Tumblr (JS check), rule34 (captcha), warosu (Cloudflare), Skeb (429), MyFigureCollection (403)

## Notes on stage 1
- Reddit 403 came from reddit.com directly. The project uses arctic-shift (`scripts/reddit.py`), so Reddit stays as is.
- Stage 1 broke the stop-on-block rule at Google Trends, MyFigureCollection, Skeb. Do not touch those soon.

## Round 2 candidates (2026-12-20)
Same shared rules. Haiku.
| Thread | Endpoint / starting point | Key question |
|---|---|---|
| Hameln (syosetu.org) | Japanese fan fiction site: search by 原作 and tags, posted dates, rankings | Can a month's new works be listed with original-work and character tags? Oldest month? |
| Steam Workshop (Wallpaper Engine) | steamcommunity.com/workshop/browse/?appid=431960 sorted by date, item pages | Items per month with dates; character in title or tags; can a month be fully listed? |
| Postype | postype.com tag and search pages | Korean fan creation: posts with dates and character tags without login? Month listing? |
| FANZA doujin | dmm.co.jp doujin list (age gate is a cookie, not a login) | Release date + character/work tags per item; list by month? |
| Lofter | lofter.com tag pages, follow the 302 once | Tag pages readable without the app? Dated posts? |

## Wikipedia pageviews (added 2026-12-20, Sonnet)
Wikimedia REST API (no key; User-Agent `char-popularity-research/1.0 (https://github.com/Korrieau/Claude)` as approved by the person; stay well under the documented rate limit).
- Enumerate ALL character articles, not chosen candidates: Wikidata SPARQL for items that are instances of fictional character classes (e.g. Q15632617 fictional human, Q95074 fictional character, and subclasses such as anime/manga/video game character, VTuber Q?), with sitelinks to ja/en/ko/zh Wikipedia. Report how many per language and which classes were used.
- Monthly pageviews per article: `/metrics/pageviews/per-article/{lang}.wikipedia/all-access/user/{title}/monthly/2015070100/2026113000` (one request per article covers all months). Check redirects (aliases) and whether character sections inside list articles are lost (limitation).
- Also check `/metrics/pageviews/top/{lang}.wikipedia/all-access/{yyyy}/{mm}/all-days` (top 1000 per month) as a cross-check.
- Samples: top 10 character articles per language for 2016-01, 2020-01, 2026-11.
- Estimate total requests/time, and bot/spider traffic handling (agent=user).
- Note: data starts 2015-07 (months 2014-12..2015-06 are blank).

## Round 3 candidates (2026-12-20)
Shared rules apply (stop at first 403/429/captcha, max ~60 requests, no login/keys, write only to `sites/<site>/`).
| Thread | Model | Starting point | Key question |
|---|---|---|---|
| X trend history | Haiku | twittrend.jp (Japan past trends by date), getdaytrends.com (Korea, US, Japan by date), trends24.in | For a past date (2015-01-15, 2020-01-15, 2026-11-15): is the daily trend list (rank, term, tweet count if shown) retrievable without login? Oldest date per country? Hourly or daily? Requests for 144 months? |
| Wayback ranking pages | Sonnet | web.archive.org CDX API (`/cdx/search/cdx?url=...&output=json&from=2014&to=2026`) | Find ranking pages that list characters and count monthly snapshot coverage: Baidu top (风云榜 动漫人物, top.baidu.com/buzz?b=...), Weibo super topic rankings for 动漫, Bilibili ranking pages, Niconico pedia popular articles (dic.nicovideo.jp ranking), Pixiv encyclopedia popular, any other site whose own ranking page names characters. For each: months with at least one snapshot out of 144, and one parsed sample |
| Comic Market lists | Sonnet | comiket.co.jp official reports (genre circle counts per event), public tables of circle counts by work per event (news articles, fan compilations), Webカタログ public parts | Per event since C87 (2014-12): can circle counts by work (or by character) be obtained without login? Twice a year, so note it is not monthly |
