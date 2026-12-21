#!/bin/bash
# Re-run the character/IP lifecycle chain and H1 with a different rank band (robustness check).
# usage: robustness_run.sh K   -> outputs in /tmp/rob/K
set -e
K=$1; D=/tmp/rob/$K; mkdir -p $D
cd "$(dirname "$0")"
export LIFE_OUT=$D RD_DIR=$D BAND_K=$K DEPTH_CAP=$K H1_OUT=$D/h1
mkdir -p $D/h1
python3 analysis_lifecycle.py danbooru pixiv_ranking nico > $D/log.txt 2>&1
python3 analysis_history.py >> $D/log.txt 2>&1
python3 analysis_axes.py >> $D/log.txt 2>&1
python3 analysis_genre.py >> $D/log.txt 2>&1
python3 analysis_h1.py danbooru pixiv_ranking >> $D/log.txt 2>&1
echo done $K
