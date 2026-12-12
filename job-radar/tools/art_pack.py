#!/usr/bin/env python3
"""Pack art/c/*.webp and art/office/*.webp into a few JSON files for the claude.ai artifact.

The artifact can hold at most 511 published files, and company banners / office photos keep growing.
Packed, they take ~20 files instead of hundreds. The app (tools/gk_ui.js, artifact only) swaps
"art/c/..." and "art/office/..." addresses for blob URLs from these packs. The phone app (PWA) still
serves the plain files.

usage: python3 job-radar/tools/art_pack.py            -> job-radar/artpack/{index.json, aNN.json}
       prints the `files` map to publish (artpack/* plus null for every packed path)
"""
import base64, json, shutil
from pathlib import Path

R = Path(__file__).resolve().parent.parent
OUT = R / "artpack"
MAX_RAW = 700_000          # bytes of images per pack (~0.95 MB as base64 JSON)


def main():
    files = sorted(p for d in ("art/c", "art/office") for p in (R / d).glob("*.webp"))
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    packs, cur, size = [], {}, 0
    for p in files:
        b = p.read_bytes()
        if cur and size + len(b) > MAX_RAW:
            packs.append(cur); cur, size = {}, 0
        cur[p.relative_to(R).as_posix()] = base64.b64encode(b).decode()
        size += len(b)
    if cur:
        packs.append(cur)
    index = {}
    for i, pk in enumerate(packs, 1):
        name = f"a{i:02d}.json"
        (OUT / name).write_text(json.dumps(pk, separators=(",", ":")), "utf-8")
        for k in pk:
            index[k] = name
    (OUT / "index.json").write_text(json.dumps(index, separators=(",", ":")), "utf-8")
    print(json.dumps({"packs": len(packs), "images": len(index)}))


if __name__ == "__main__":
    main()
