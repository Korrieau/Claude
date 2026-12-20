# Collection briefs (v2, 2026-12-20)

One thread per site, environment Char-popularity. Repo Korrieau/Claude, base branch `claude/lucid-fermat-skiyfg`.

## Shared steps for every collection thread
1. Check out the base branch. Restore data: `cd char-popularity && mkdir -p data && tar -xJf data-archive/raw-snapshot.tar.xz -C data`
2. `cd scripts && pip install requests >/dev/null` if needed.
3. Run the smoke command below. Paste its output into `char-popularity/sites/<site>/collect.md` and reply to the
   person in 3 short Korean lines. If the smoke output looks wrong (zero rows, parse errors), stop and message
   the main spec thread with the output; do not edit the parsing yourself unless your model is Sonnet.
4. **Do not run collectors in the background.** The container stops a while after your turn ends, and a
   background process dies with it. Instead run the full command in the foreground, in chunks, inside your turn:
   `cd char-popularity/scripts && timeout 570 <full command>; echo exit=$?`
   - exit=124 means the chunk timed out: normal, run the same line again (every collector resumes from its saved state).
   - exit=0 means done. exit=3 means blocked: save (next point), schedule a send_later in 1 hour, end the turn.
   - Never lower the request interval.
5. **Save after every chunk** to the shared project folder, because the container disk is lost when it stops:
   `mkdir -p /mnt/project-files/char-popularity-raw && rsync -a char-popularity/data/raw/<raw folder> /mnt/project-files/char-popularity-raw/ && rsync -a char-popularity/data/logs/ /mnt/project-files/char-popularity-raw/logs/`
   At the start of every turn (and after any restart), restore first:
   `rsync -a /mnt/project-files/char-popularity-raw/<raw folder name> char-popularity/data/raw/` (if it exists).
6. Keep running chunks one after another in the same turn until the collector finishes. Before each turn ends,
   also schedule a send_later in 20 minutes as a backup so the run continues if the turn ends early. Report to the
   person only when blocked or done.
7. When done: `tar -cJf data-archive/<site>-raw.tar.xz -C data raw/<raw folder>` and commit it with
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

## Blocked-source rule (user, 2026-12-20)
- Do not retry a blocked source blindly. After one block (exit 3, 403/429/captcha), look for another route at once: an alternate archive or mirror, a different endpoint of the same site, or a public dump.
- Try each alternate with at most 3 requests. If one works, switch the collector to it and record the switch in the log.
- If no route looks viable, drop the source and report it as dropped, with what you tried.

## Error reporting rule (2026-12-20, from the person)
Report any collection error immediately in your thread, not at the next progress report:
HTTP 404, 403, 429, 5xx, Cloudflare or captcha pages, empty pages where data is expected, proxy or network errors,
and script crashes. Say which site, which URL or step, the error, and what you will do next
(retry once, switch route per the blocked-source rule, or stop). Then message the spec thread.
