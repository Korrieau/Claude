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
for g in jp jpb cn cnb kr; do run cc-$g python3 -u crosscheck.py $g 50; done
run resolve-reddit python3 -u resolve_ip_targets.py reddit
run resolve-dc python3 -u resolve_ip_targets.py dc
run pxrank python3 -u pixiv_ranking.py
sleep 3; pgrep -fa "python3 -u" | awk '{print $4,$5,$6}'
run trends python3 -u trends_ladder.py
for k in 0 1 2; do run reddit$k bash -c "while pgrep -f '^python3 -u resolve_ip_targets.py reddit' >/dev/null; do sleep 60; done; python3 build_reddit_chars.py >/dev/null && python3 -u reddit.py $k 3"; done
run dc bash -c 'while pgrep -f "^python3 -u resolve_ip_targets.py dc" >/dev/null; do sleep 60; done; python3 -u dc_gallery.py'
run anilist python3 -u anilist_favs.py
run pxnative python3 -u pixiv_native_counts.py 100
run nico-native python3 -u nico_native.py 1000
run reddit-native python3 -u reddit_native.py
