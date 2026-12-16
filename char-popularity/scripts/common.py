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
