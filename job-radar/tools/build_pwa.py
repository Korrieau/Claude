#!/usr/bin/env python3
"""Build job-radar/pwa/index.html from job-radar-app.html (+ shim, PWA head tags). Also syncs art/ and fonts/."""
import shutil
from pathlib import Path
R = Path(__file__).resolve().parent.parent
app = (R / "job-radar-app.html").read_text("utf-8")
shim = (R / "tools" / "pwa_shim.js").read_text("utf-8")
head = ('<meta name="theme-color" content="#111111"><meta name="apple-mobile-web-app-capable" content="yes">'
        '<meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="black">'
        '<meta name="apple-mobile-web-app-title" content="Job Radar"><meta name="format-detection" content="telephone=no">'
        '<link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="icons/apple-touch-icon.png">'
        '<link rel="icon" type="image/png" href="icons/icon-192.png">')
assert app.count("</head>") == 1
app = app.replace("</head>", head + "</head>", 1)
i = app.index("\n<script>\n")  # first app script
app = app[:i] + "\n<script>\n" + shim + "\n</script>" + app[i:]
reg = '<script>if("serviceWorker" in navigator)addEventListener("load",function(){navigator.serviceWorker.register("sw.js").catch(function(){})});</script>\n'
app = app.replace("</body>", reg + "</body>") if "</body>" in app else app + reg
(R / "pwa").mkdir(exist_ok=True)
(R / "pwa" / "index.html").write_text(app, "utf-8")
for d in ("art", "fonts", "ba"):
    shutil.copytree(R / d, R / "pwa" / d, dirs_exist_ok=True)
print("ok", len(app) // 1024, "KB")
