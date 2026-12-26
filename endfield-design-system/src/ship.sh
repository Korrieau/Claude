#!/bin/bash
# ship.sh deck.js name : the whole road in one go. build, render, audit, contact sheet. Output in local/out/.
cd "$(dirname "$0")/.."; mkdir -p local/out; O=local/out/$2
src/build.sh "$1" "$O.pptx" 2>&1 | grep -E "CHECK|Error|error"
src/render.sh "$O.pptx" "$O-render" >/dev/null || exit 1
python3 - "$O-render" "$O-sheet.jpg" <<'P'
import sys,glob
from PIL import Image
F=sorted(glob.glob(sys.argv[1]+'/s-*.png'));c=2;o=Image.new('RGB',(c*966,-(-len(F)//c)*546),(40,40,40))
for i,f in enumerate(F):o.paste(Image.open(f).convert('RGB').resize((960,540),3),(i%c*966,i//c*546))
o.save(sys.argv[2],quality=88);print(len(F),'slides ->',sys.argv[2])
P
python3 src/audit.py "$O.pptx"
