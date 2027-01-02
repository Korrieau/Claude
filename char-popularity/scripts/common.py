"""Shared helpers: polite HTTP session, checkpoints, month utilities."""
import json
import os
import time
from datetime import date

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
CSV = os.path.join(ROOT, "data", "csv")

UA = "CharPopularityResearch/0.1 (personal non-commercial research)"
BROWSER_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/130.0 Safari/537.36")


class Polite:
    """HTTP session with minimum interval between requests and backoff."""

    def __init__(self, min_interval=1.0, ua=UA, headers=None):
        self.s = requests.Session()
        self.s.headers["User-Agent"] = ua
        if headers:
            self.s.headers.update(headers)
        self.min_interval = min_interval
        self.last = 0.0
        self.n = 0

    def get(self, url, params=None, tries=6, **kw):
        for attempt in range(tries):
            wait = self.min_interval - (time.time() - self.last)
            if wait > 0:
                time.sleep(wait)
            self.last = time.time()
            self.n += 1
            try:
                r = self.s.get(url, params=params, timeout=60, **kw)
            except requests.RequestException as e:
                print(f"  net error {e!r}, retry {attempt}")
                time.sleep(5 * 2 ** attempt)
                continue
            if r.status_code in (429, 500, 502, 503, 504, 520, 522, 524):
                print(f"  HTTP {r.status_code} {url} {params}: {r.text[:120]!r}, backoff {attempt}", flush=True)
                time.sleep(10 * 2 ** attempt)
                continue
            return r
        raise RuntimeError(f"giving up on {url} {params}")

    def post(self, url, **kw):
        wait = self.min_interval - (time.time() - self.last)
        if wait > 0:
            time.sleep(wait)
        self.last = time.time()
        self.n += 1
        return self.s.post(url, timeout=60, **kw)


def load_json(path, default):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return default


def save_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False)
    os.replace(tmp, path)


def month_bounds(ym):
    """'2024-01' -> ('2024-01-01', '2024-01-31')."""
    y, m = map(int, ym.split("-"))
    start = date(y, m, 1)
    nxt = date(y + (m == 12), m % 12 + 1, 1)
    end = date.fromordinal(nxt.toordinal() - 1)
    return start.isoformat(), end.isoformat()


def months(start="2014-12", end="2026-11"):
    y, m = map(int, start.split("-"))
    ey, em = map(int, end.split("-"))
    out = []
    while (y, m) <= (ey, em):
        out.append(f"{y:04d}-{m:02d}")
        y, m = y + (m == 12), m % 12 + 1
    return out


# ---- v2 collection helpers (2026-12-20) ----
import subprocess
import sys
from datetime import datetime, timezone

BLOCK_CODES = (403, 429, 503, 520)
CAPTCHA = ("captcha", "cf-challenge", "Just a moment", "百度安全验证", "Attention Required")


class Blocked(RuntimeError):
    """Raised when a site blocks us twice in a row; the collector must stop and be resumed later."""


class Guarded(Polite):
    """Polite session that stops on blocks instead of hammering.

    First 403/429/503/520/captcha: sleep `cooldown` seconds, retry once.
    Second in a row: write a block record to the log and raise Blocked (exit code 3 via run_guarded).
    """

    def __init__(self, site, min_interval=2.0, cooldown=1800, **kw):
        super().__init__(min_interval=min_interval, **kw)
        self.site, self.cooldown, self.log = site, cooldown, CollectionLog(site)

    def _blocked(self, r):
        if r.status_code in BLOCK_CODES:
            return True
        head = r.text[:3000] if "text" in r.headers.get("Content-Type", "") else ""
        return any(c in head for c in CAPTCHA)

    def get(self, url, params=None, **kw):
        for attempt in (0, 1):
            wait = self.min_interval - (time.time() - self.last)
            if wait > 0:
                time.sleep(wait)
            self.last = time.time()
            self.n += 1
            try:
                r = self.s.get(url, params=params, timeout=60, **kw)
            except requests.RequestException as e:
                self.log.event("net_error", url=url, error=repr(e)[:200])
                time.sleep(30)
                continue
            if not self._blocked(r):
                self.log.requests += 1
                return r
            self.log.event("block", url=url, status=r.status_code, attempt=attempt)
            if attempt == 0:
                time.sleep(self.cooldown)
        self.log.save()
        raise Blocked(f"{self.site}: blocked twice at {url}")


class CollectionLog:
    """Per-site collection record: script version, requests, blocks, gaps. data/logs/<site>.json"""

    def __init__(self, site):
        self.path = os.path.join(ROOT, "data", "logs", f"{site}.json")
        self.d = load_json(self.path, {"site": site, "runs": [], "events": []})
        self.requests = 0
        try:
            commit = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True).strip()
        except Exception:
            commit = "unknown"
        self.run = {"started": now_utc(), "commit": commit, "argv": sys.argv[1:], "requests": 0}
        self.d["runs"].append(self.run)

    def event(self, kind, **kw):
        self.d["events"].append({"t": now_utc(), "kind": kind, **kw})
        self.save()

    def save(self):
        self.run["requests"] = self.requests
        self.run["updated"] = now_utc()
        save_json(self.path, self.d)


def now_utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def run_guarded(main):
    """Run a collector; exit code 3 means 'blocked, resume later' (checkpoints are kept)."""
    try:
        main()
    except Blocked as e:
        print("BLOCKED:", e, flush=True)
        sys.exit(3)


def utc_month_range(ym):
    """'2024-01' -> (unix start, unix end) in UTC."""
    import calendar
    y, m = map(int, ym.split("-"))
    a = calendar.timegm((y, m, 1, 0, 0, 0))
    b = calendar.timegm((y + (m == 12), m % 12 + 1, 1, 0, 0, 0))
    return a, b
