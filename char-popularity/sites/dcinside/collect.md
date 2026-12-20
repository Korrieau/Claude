# DCinside collection - smoke test (2026-12-20)

## Smoke output (`python3 dc_all.py count --smoke`)
```
projectmx 블루 아카이브 pages 161483 first 2022-12-17T19:31:44+09:00 {'2020-01': None, '2020-02': -406041, '2026-11': 252488}
done 31 requests
```
- Works: 31 requests, no block. 2026-11 = 252,488 visible posts (matches the earlier ~250k/month estimate).
- `2020-02: -406041` is a smoke-only artifact (smoke skips months, so the difference spans unrelated boundaries). Ignore.
- projectmx visible history starts 2022-12-17 (older posts are gone from the list).

## `discover` output
- `dc_all.py discover` is unusable as written: it gives 3,838 galleries with category `None` (page links only, no category).
- Real category data is on the pages. Gallery counts per category (2026-12-20):

| Type | 게임 | 만화/애니 |
|---|---|---|
| mgallery (minor), `/m` | 13,228 | 7,253 |
| mini, `/n` | see page | see page |
| main, `/` | 66 | 13 |

- Full lists come from POST `/ajax/minor_ajax/get_under_gall` (`under_name` = layer id, e.g. `LayerM_21`); the page itself shows only ~159 per category.
- Cost: one gallery = about 1,500-2,500 requests (~1 h at 1 s). ~20,000 galleries = ~20,000 h. Not feasible as "every gallery".

## Decision needed
Limit the gallery list (see thread message). Full run not started.
