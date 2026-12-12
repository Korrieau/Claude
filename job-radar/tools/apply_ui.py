#!/usr/bin/env python3
"""Insert tools/gk_ui.css and tools/gk_ui.js (RECRUIT UI layer) into job-radar-app.html. Idempotent.
Also removes the retired Blue Archive layer (BA-UI markers) if still present."""
import re
from pathlib import Path
R = Path(__file__).resolve().parent.parent
p = R / "job-radar-app.html"
s = p.read_text("utf-8")
m = re.search(r"/\* ===== Blue Archive design \(see design-notes-bluearchive\.md\).*?(?=</style>)", s, re.S)
if m: s = s[:m.start()] + s[m.end():]
for tag in ("BA-UI-CSS", "BA-UI-JS", "GK-UI-CSS", "GK-UI-JS"):
    s = re.sub(r"/\*%s\*/.*?/\*/%s\*/\n?" % (tag, tag), "", s, flags=re.S)
s = s.replace('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@700&display=swap">\n', "")
css = (R / "tools" / "gk_ui.css").read_text("utf-8")
js = (R / "tools" / "gk_ui.js").read_text("utf-8")
start = s.index("<script>\n/* ---------- constants")
style_end = s.rindex("</style>", 0, start)
s = s[:style_end] + "/*GK-UI-CSS*/\n" + css + "\n/*/GK-UI-CSS*/\n" + s[style_end:]
start = s.index("<script>\n/* ---------- constants")
end = s.index("</script>", start)
s = s[:end] + "/*GK-UI-JS*/\n" + js + "\n/*/GK-UI-JS*/\n" + s[end:]
link = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+KR:wght@300;400;500;600&family=Poppins:ital,wght@0,100;0,200;0,300;0,400;0,500;0,600;1,100;1,300&family=Gowun+Batang:wght@400;700&display=swap">'
s = re.sub(r'<link rel="stylesheet" href="https://fonts.googleapis.com/css2\?family=(Outfit|IBM\+Plex)[^"]*">\n?', "", s)
s = s.replace('<meta name="claude:viewport-fit-sides" content="cover">', '<meta name="claude:viewport-fit-sides" content="cover">\n' + link, 1)
p.write_text(s, "utf-8")
print("ok", len(s) // 1024, "KB")
