#!/bin/bash
S=/tmp/claude-0/s/861791423991/scratchpad; R=/home/user/Claude/char-popularity/data/raw
n=$(pgrep -f "supervise.sh" | wc -l); if [ "$n" -lt 10 ]; then (cd /home/user/Claude/char-popularity/scripts && ./start_all.sh >/dev/null 2>&1); echo "relaunched"; fi
d=$(python3 -c "import json,glob;print(sum(1 for f in glob.glob('$R/danbooru/*.json') if json.load(open(f)).get('done')))")
echo "$(date +%H:%M) dan=$d $(python3 -c "import json;print(' '.join(g+'='+str(sum(1 for v in json.load(open('$R/cross_'+g+'_top50.json')).values() if len(v)>=45))+'/145' for g in ['jp','cn','kr']))" 2>/dev/null) px=$(ls $R/pixiv_ranking|wc -l) pxn=$(python3 -c "import json;d=json.load(open('$R/pixiv_native_counts.json'));print(sum(len(v) for v in d.values()))" 2>/dev/null)/28800 trends=$(tail -n1 $S/trends.log|cut -c1-14) ani=$(tail -n1 $S/anilist.log|cut -c1-9) dc=$(ls $R/dc|wc -l) reddit=$(ls $R/reddit 2>/dev/null|wc -l) sup=$(pgrep -f supervise.sh|wc -l)"
