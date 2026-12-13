#!/usr/bin/env python3
"""Insert tools/gk_ui.css and tools/gk_ui.js (RECRUIT UI layer) into job-radar-app.html. Idempotent.
Also removes the retired Blue Archive layer (BA-UI markers) if still present."""
import json, re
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
link = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&family=Bebas+Neue&display=swap">'
s = re.sub(r'<link rel="stylesheet" href="https://fonts.googleapis.com/css2\?family=(?:Outfit|IBM\+Plex|Noto\+Sans\+KR:wght@400;500;700;900)[^"]*">\n?', "", s)
s = s.replace('<meta name="claude:viewport-fit-sides" content="cover">', '<meta name="claude:viewport-fit-sides" content="cover">\n' + link, 1)
# user company tiers (tools/company_tiers.json) baked into the app
_tiers = json.loads((R / "tools" / "company_tiers.json").read_text("utf-8"))["tiers"]
s = re.sub(r"/\*CO-TIERS\*/.*?/\*/CO-TIERS\*/", lambda m: "/*CO-TIERS*/const COMPANY_TIERS=" + json.dumps(_tiers, separators=(",", ":")) + ";/*/CO-TIERS*/", s, count=1, flags=re.S)
p.write_text(s, "utf-8")
print("ok", len(s) // 1024, "KB")
