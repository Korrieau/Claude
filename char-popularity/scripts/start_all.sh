#!/bin/bash
# Relaunch every collector (safe after a container restart; all resume from checkpoints).
cd "$(dirname "$0")"
S=/tmp/claude-0/s/861791423991/scratchpad; mkdir -p "$S"
L=../data/raw/months-split; mkdir -p $L
python3 -c "
from common import months
ms=months()
for i in range(3): open('$L/dan-'+str(i)+'.txt','w').write(' '.join(ms[i::3]))"
run(){ pgrep -f "supervise.sh $1 " >/dev/null || setsid nohup ./supervise.sh "$@" >/dev/null 2>&1 < /dev/null & }
for i in 0 1 2; do run dan-$i python3 -u danbooru_monthly.py $(cat $L/dan-$i.txt); done
for g in jp cn kr; do run cc-$g python3 -u crosscheck.py $g 50; done
run pxrank python3 -u pixiv_ranking.py
sleep 3; pgrep -fa "python3 -u" | awk '{print $4,$5,$6}'
