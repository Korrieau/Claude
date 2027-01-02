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
