# Reddit 보강 수집 - smoke test (2026-12-20)

Command: `python3 reddit_native.py --smoke`
Subreddit: anime (SUBS[3]), month: 2020-01
Output:
```
anime 2020-01 3300
done 34 requests
exit=0
```
Result: 3,300 posts, 34 requests, no errors. Parsing looks normal. No script changes.

## Full collection result (2026-12-21)

- Method: Arctic Shift post search, monthly, 1.5s interval, one connection, foreground 10-minute chunks. Resumable.
- Subreddits: 15 (anime, manga, AnimeSketch, moescape, VirtualYoutubers, gachagaming, visualnovels, OtomeIsekai, Fanart, Animemes, anime_irl, cosplay, awwnime, AnimeART, Animewallpaper)
- Months per subreddit: 144 each
- Total posts: 3,207,831
- Empty months left after re-fetch: 169 (mostly early months before a subreddit existed or small subreddits). Counts per subreddit: OtomeIsekai 55, VirtualYoutubers 36, gachagaming 29, Animemes 12, anime_irl 5, AnimeART 1, AnimeSketch 1.
- Errors: one network error (04:08 UTC, resumed), several transient non-JSON API responses (resumed after retry). No 403/429/block.
- Aggregate endpoint (`/aggregate`) tested 4 times: all "Timeout, slow down". Not used.
- Known issue: earlier runs stored some empty months from transient errors. These were re-fetched in the final pass.
