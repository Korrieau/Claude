#!/bin/bash
# render.sh deck.pptx outdir -> outdir/s-N.png at 1920x1080
# Goes through ODP so LibreOffice's Asian/Latin auto-spacing (absent in PowerPoint) can be switched off.
set -e; D=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); B=$(basename "${1%.pptx}"); mkdir -p "$2"; cd "$2"
P="-env:UserInstallation=file:///tmp/lo-$$"
timeout 100 soffice "$P" --headless --convert-to odp --outdir . "$D" >/dev/null 2>&1
python3 - "$B.odp" <<'P'
import sys,zipfile,re,shutil
f=sys.argv[1];zi=zipfile.ZipFile(f);zo=zipfile.ZipFile(f+'.t','w',zipfile.ZIP_DEFLATED)
for i in zi.infolist():
    b=zi.read(i)
    if i.filename in('content.xml','styles.xml'):
        s=b.decode();s=re.sub(r' style:text-autospace="[^"]*"','',s);s=s.replace('<style:paragraph-properties','<style:paragraph-properties style:text-autospace="none"');b=s.encode()
    zo.writestr(i,b)
zo.close();shutil.move(f+'.t',f)
P
timeout 100 soffice "$P" --headless --convert-to pdf --outdir . "$B.odp" >/dev/null 2>&1
rm -rf "/tmp/lo-$$" "$B.odp" s-*.png; pdftoppm -png -scale-to-x 1920 -scale-to-y 1080 "$B.pdf" s; ls s-*.png
