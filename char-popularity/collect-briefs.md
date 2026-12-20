# Collection briefs (v2, 2026-12-20)

One thread per site, environment Char-popularity. Repo Korrieau/Claude, base branch `claude/lucid-fermat-skiyfg`.

## Shared steps for every collection thread
1. Check out the base branch. Restore data: `cd char-popularity && mkdir -p data && tar -xJf data-archive/raw-snapshot.tar.xz -C data`
2. `cd scripts && pip install requests >/dev/null` if needed.
3. Run the smoke command below. Paste its output into `char-popularity/sites/<site>/collect.md` and reply to the
   person in 3 short Korean lines. If the smoke output looks wrong (zero rows, parse errors), stop and message
   the main spec thread with the output; do not edit the parsing yourself unless your model is Sonnet.
4. Run the full command in the background with `nohup ... > ../data/logs/<site>.out 2>&1 &`.
   Exit code 3 = blocked: wait 1 hour, run the same command again (it resumes). Never lower the request interval.
5. Schedule your own check every 2 hours (send_later); on each check report nothing unless blocked or done.
6. When done: `tar -cJf data-archive/<site>-raw.tar.xz -C data raw/<raw folder>` and commit it with
   `data/logs/<site>.json` to your branch, push, reply to the person with totals, message the main spec thread.
Never run `start_all.sh`, `status.sh`, `supervise.sh`. Never touch other sites' files.

## Sites
| Thread | Model | Smoke | Full | Raw folder | Est. time |
|---|---|---|---|---|---|
| Pixiv 랭킹 보강 | Haiku | `python3 pixiv_ranking.py 4 --smoke` | `python3 pixiv_ranking.py 4` | raw/pixiv_ranking | ~5 h |
| 니코니코 보강 | Haiku | `python3 nico_native.py 3000 --smoke` | `python3 nico_native.py 3000` | raw/nico_native_v2.json | ~2 h |
| 레딧 보강 | Haiku | `python3 reddit_native.py --smoke` | `python3 reddit_native.py` | raw/reddit_native | ~8 h |
| 4chan /a/ | Sonnet | `python3 fourchan.py a all --smoke` | `python3 fourchan.py a all` | raw/fourchan | ~30 h |
| 4chan /v/ | Sonnet | `python3 fourchan.py v all --smoke` | `python3 fourchan.py v all` | raw/fourchan | ~30 h |
| 4chan /vg/ | Sonnet | `python3 fourchan.py vg all --smoke` | `python3 fourchan.py vg all` | raw/fourchan | ~20 h |
| e-hentai | Sonnet | `python3 ehentai.py --smoke` | `python3 ehentai.py` | raw/ehentai | ~40-80 h |
| 디시 | Sonnet | `python3 dc_all.py count --smoke`, then `python3 dc_all.py discover` and fill categories in raw/dc_all_galleries.json | `python3 dc_all.py count` | raw/dc_all | galleries x <1 h |

Sonnet threads may fix parsing in their own script if the smoke test shows the site's HTML/JSON differs, and must
describe the change in collect.md. After collection the main spec thread runs `build_native.py`,
`build_pixiv_native.py`, `fetch_char_ip.py` and `build_standard.py`.
