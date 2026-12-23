#!/bin/bash
# build.sh deck.json out.pptx   (previews and web pages land in out-pages/)
set -e; D=$(cd "$(dirname "$0")" && pwd); O="${2%.pptx}-pages"; export NODE_PATH="${NODE_PATH:-$(npm root -g)}"
node "$D/make.js" "$1" "$O"; python3 "$D/topptx.py" "$O" "$2"
