# 4chan /a/ collection
## Smoke output (python3 fourchan.py a all --smoke)
```
2020-01 total 1266868 sample 400 names 18
2020-01 counted 2 [('nice_(to_be_hero_x)', [60, '"nice" hero']), ('clarion', [7, '"clarion"'])]
phrase check 26 <= 28
done 21 requests
```
No parsing changes made. Full run started 2026-12-20 (python3 fourchan.py a all).

## Full run result (2026-12-20/21)
- Source: desuarchive.org FoolFuuka search API, board /a/, 2014-12 .. 2026-11 (144 months), 1 connection, 2 s interval, no 403/404/429/Cloudflare on the API.
- Settings: first ~4 months (2014-12..2015-03, in a.json) were sampled with 8 pages/hour and up to 200 candidates (old defaults, a.json meta still says so); all later months used 4 pages/hour and up to 100 candidates. No parsing changes.
- Output files (4 ranges): raw/fourchan/a.json, a_2018-01_2020-12.json, a_2021-01_2023-12.json, a_2024-01_2026-11.json
- Archive: data-archive/fourchan-a-raw.tar.xz
- Known data issue: some name queries are generic (e.g. lin_(changed) -> "the human"); main spec thread should review aliases.
