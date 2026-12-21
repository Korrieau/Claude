# e-hentai collection log

## Smoke test (2026-12-20)
Command: `python3 ehentai.py --smoke`

First run: **0 rows** ("done 1 requests", log event `empty_page`).
Cause: script set cookie `sl=dm_1` (digit one). The valid value is `dm_l` (letter L, compact list). The site ignored
it and returned the thumbnail layout, which the parser cannot read.

Fix (only change): `ehentai.py` cookie `sl=dm_l`.

Second run, 2 pages, 50 rows, tags present:
```
2026-12-20 01:43 Artist CG ['character:nobara kugisaki', 'parody:jujutsu kaisen']
2026-12-20 01:30 Doujinshi ['character:ronova', 'language:chinese', 'language:translated', 'parody:genshin impact']
2026-12-20 00:41 Non-H ['language:english', 'parody:kirby']
rows 25 next 4418460 / rows 25 next 4418408
```
Note: many galleries have no `character:` tag (e.g. only language + parody).

## Full run
`nohup python3 ehentai.py > ../data/logs/ehentai.out 2>&1 &` (resumes via data/raw/ehentai/_cursor.json)

## 2026-12-20 request-saving change (sequential only, 2s interval kept)
- Public Internet Archive dump (item `panda-metadata-thumbnails-dump-v1`, CC BY-NC-SA 4.0) holds the same list pages
  (category, posted time, tags, title) for every gallery up to 2019-07-26. 1 download of 116 MB (1 request to archive.org).
- `scripts/ehentai_dump_import.py` parses it into `data/raw/ehentai/YYYY-MM.json` with the same schema and category filter.
  Result: 696,133 rows read, 278,815 kept, months 2014-12 .. 2019-07 (56 files). Source is ExHentai index pages (same database).
- Live walk now only needs `--from 2019-07 --to 2026-11` (about 16 h instead of 30+ h).
- Not done (would change the data definition): `-language:translated` search would cut about 39 % of rows.

## Stopped (2026-12-20, person's decision: "익헨 포기")
- Covered months: 2014-12 .. 2019-07 (IA dump) and 2024-12 (partial, ends near 2024-12) .. 2026-11 (live).
- **Not collected: 2019-08 .. 2024-11.** Do not read e-hentai as a continuous series across that gap.
- 514,866 galleries in 80 month files. Archive: `data-archive/ehentai-raw.tar.xz` (24 MB), parse/schema as in the scripts.
- One IP ban at 2026-12-20 15:53 UTC after ~11 h at 2 s interval; lifted within 2.1 h; resumed at 5 s interval.
- Cursor at stop: next gid 3153625 (`_cursor.json` inside the archive).
