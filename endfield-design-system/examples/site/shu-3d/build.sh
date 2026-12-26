#!/bin/bash
# build.sh picture-folder node-folder(with three + esbuild) out.html
cd "$(dirname "$0")"; NODE_PATH="$2/node_modules" "$2/node_modules/.bin/esbuild" main.js --bundle --minify --format=iife --charset=utf8 --outfile="$1/world.js" --log-level=warning && python3 ../../../src/site.py index.src.html "$3" "$1"
