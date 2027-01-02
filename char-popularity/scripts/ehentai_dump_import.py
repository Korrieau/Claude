"""Import the public 2019-07-26 e-hentai/exhentai index dump (Internet Archive item
"panda-metadata-thumbnails-dump-v1", file "exhentai index archive.7z") into data/raw/ehentai/YYYY-MM.json.

Why: the dump holds the same list pages as the live site (25 galleries per page, category, posted time, tags,
title) for every gallery posted up to 2019-07-26. Reading it costs 1 download instead of ~15k live requests.
Same output schema and same category filter as ehentai.py, so both sources merge by gallery id.

usage: python3 ehentai_dump_import.py /path/to/exhentai-index-archive-dir
  where the directory holds the two folders "All categories except Artist+Game CG and Cosplay" and
  "Only Artist+Game CG and Cosplay" with the inner "Pages *.7z" files (extracted from the outer .7z).
Needs: pip install py7zr. Inner archives are unpacked one at a time in a temp dir.
"""
import html
import os
import re
import shutil
import sys
import tempfile
from datetime import datetime, timezone

import py7zr

from common import RAW, load_json, save_json

SRC = sys.argv[1]
D = os.path.join(RAW, "ehentai")
KEEP = {"Doujinshi", "Manga", "Artist CG", "Game CG", "Cosplay", "Non-H"}
START = datetime(2014, 12, 1, tzinfo=timezone.utc).timestamp()
END = datetime(2026, 12, 1, tzinfo=timezone.utc).timestamp()

ROW = re.compile(r"<tr[^>]*>(.*?)</tr>", re.S)
GID = re.compile(r"/g/(\d+)/([0-9a-f]+)/")
POSTED = re.compile(r'id="posted_\d+"[^>]*>([0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2})<')
CAT = re.compile(r'class="cn ct\w*"[^>]*>([^<]+)<')
TAG = re.compile(r'title="([a-z]+:[^"]+)"')
TITLE = re.compile(r'class="glink">([^<]+)<')


def parse(page):
    for row in ROW.findall(page):
        g, p = GID.search(row), POSTED.search(row)
        if not (g and p):
            continue
        c, ti = CAT.search(row), TITLE.search(row)
        yield (g.group(1), p.group(1), c.group(1) if c else None, sorted(set(TAG.findall(row))),
               html.unescape(ti.group(1)) if ti else None)


def main():
    buf, seen, kept = {}, 0, 0
    for folder in sorted(os.listdir(SRC)):
        fp = os.path.join(SRC, folder)
        if not os.path.isdir(fp):
            continue
        for name in sorted(os.listdir(fp)):
            if not name.endswith(".7z"):
                continue
            tmp = tempfile.mkdtemp(prefix="ehdump-")
            try:
                py7zr.SevenZipFile(os.path.join(fp, name)).extractall(tmp)
                for root, _, files in os.walk(tmp):
                    for f in files:
                        if not f.endswith(".html"):
                            continue
                        with open(os.path.join(root, f), errors="replace") as fh:
                            for gid, posted, cat, tags, title in parse(fh.read()):
                                seen += 1
                                ts = datetime.strptime(posted, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp()
                                if cat in KEEP and START <= ts < END:
                                    buf.setdefault(posted[:7], {})[gid] = [posted, cat, tags, title]
                                    kept += 1
            finally:
                shutil.rmtree(tmp, ignore_errors=True)
            print(folder[:20], name, "rows", seen, "kept", kept, flush=True)
    for m, d in sorted(buf.items()):
        path = os.path.join(D, f"{m}.json")
        st = load_json(path, {})
        st.update(d)
        save_json(path, st)
    print("months", len(buf), "rows seen", seen, "kept", kept)


main()
