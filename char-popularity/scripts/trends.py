"""Google Trends (web / YouTube) monthly interest, no API key.

Up to 5 terms per request; batches are chained via a shared anchor term so
all characters land on one comparable scale per (geo, property).
Terms can be Topic IDs (/m/... or /g/...) to avoid name collisions.
"""
import json
import time
import urllib.parse

import requests

from common import BROWSER_UA

TL = "2014-12-01 2026-11-30"


class Trends:
    def __init__(self, min_interval=8.0):
        self.s = requests.Session()
        self.s.headers["User-Agent"] = BROWSER_UA
        self.min_interval = min_interval
        self.last = 0
        self._warm()

    def _warm(self):
        self.s.cookies.clear()
        self.s.get("https://trends.google.com/trends/explore?geo=US")
        time.sleep(3)

    def _get(self, url, params):
        for attempt in range(7):
            w = self.min_interval - (time.time() - self.last)
            if w > 0:
                time.sleep(w)
            self.last = time.time()
            r = self.s.get(url, params=params, timeout=60)
            if r.status_code == 200:
                return json.loads(r.text[r.text.index("{"):]) if "{" in r.text[:10] or True else None
            print(f"  trends HTTP {r.status_code}: {r.text[:150]!r}", flush=True)
            if r.status_code == 400:
                raise ValueError("bad trends request")
            time.sleep(60 * (attempt + 1))
            self._warm()
        raise RuntimeError("trends blocked")

    def autocomplete(self, kw):
        r = self._get(f"https://trends.google.com/trends/api/autocomplete/{urllib.parse.quote(kw)}",
                      {"hl": "en-US", "tz": 0})
        return [(t["mid"], t["title"], t["type"]) for t in r["default"]["topics"]]

    def series(self, terms, geo="", gprop=""):
        """terms: list (<=5). returns {month: [values...]}"""
        req = {"comparisonItem": [{"keyword": t, "geo": geo, "time": TL} for t in terms],
               "category": 0, "property": gprop}
        ex = self._get("https://trends.google.com/trends/api/explore",
                       {"hl": "en-US", "tz": 0, "req": json.dumps(req)})
        w = next(x for x in ex["widgets"] if x["id"] == "TIMESERIES")
        d = self._get("https://trends.google.com/trends/api/widgetdata/multiline",
                      {"hl": "en-US", "tz": 0, "req": json.dumps(w["request"]),
                       "token": w["token"]})
        out = {}
        for p in d["default"]["timelineData"]:
            ym = time.strftime("%Y-%m", time.gmtime(int(p["time"])))
            out[ym] = p["value"]
        return out


if __name__ == "__main__":
    t = Trends()
    print(t.autocomplete("Frieren")[:3])
    s = t.series(["/g/11llbp82bm", "Frieren"], geo="JP")
    print(list(s.items())[-3:])
    s = t.series(["Frieren"], geo="KR", gprop="youtube")
    print(list(s.items())[-3:])
