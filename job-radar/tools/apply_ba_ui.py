#!/usr/bin/env python3
"""Insert tools/ba_ui.css and tools/ba_ui.js into job-radar-app.html (idempotent, between BA-UI markers)."""
import re
from pathlib import Path
R = Path(__file__).resolve().parent.parent
p = R / "job-radar-app.html"
s = p.read_text("utf-8")
css = (R / "tools" / "ba_ui.css").read_text("utf-8")
js = (R / "tools" / "ba_ui.js").read_text("utf-8")
# drop the earlier colour-only Blue Archive theme, if still there
m = re.search(r"/\* ===== Blue Archive design \(see design-notes-bluearchive\.md\).*?(?=</style>)", s, re.S)
if m: s = s[:m.start()] + s[m.end():]
s = re.sub(r"/\*BA-UI-CSS\*/.*?/\*/BA-UI-CSS\*/\n?", "", s, flags=re.S)
s = re.sub(r"/\*BA-UI-JS\*/.*?/\*/BA-UI-JS\*/\n?", "", s, flags=re.S)
start = s.index("<script>\n/* ---------- constants")
style_end = s.rindex("</style>", 0, start)
s = s[:style_end] + "/*BA-UI-CSS*/\n" + css + "\n/*/BA-UI-CSS*/\n" + s[style_end:]
start = s.index("<script>\n/* ---------- constants")
end = s.index("</script>", start)
s = s[:end] + "/*BA-UI-JS*/\n" + js + "\n/*/BA-UI-JS*/\n" + s[end:]
link = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@700&display=swap">'
if link not in s:
    s = s.replace('<meta name="claude:viewport-fit-sides" content="cover">', '<meta name="claude:viewport-fit-sides" content="cover">\n' + link, 1)
p.write_text(s, "utf-8")
print("ok", len(s) // 1024, "KB")
