# 4chan /v/ collection

## Smoke test (2026-12-20)
Command: `python3 fourchan.py v all --smoke`
```
2020-01 total 3326992 sample 400 names 19
2020-01 counted 1 [('they_(zelda)', [1473, '"they" zelda'])]
phrase check 185 <= 194
done 20 requests
```
Result: OK. Rows counted, no parse errors. No script changes.

## Full run
`nohup python3 fourchan.py v all > ../data/logs/fourchan-v.out 2>&1 &` (est. ~30 h, exit 3 = blocked, wait 1 h and rerun).
