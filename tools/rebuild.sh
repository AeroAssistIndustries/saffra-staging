#!/bin/bash
# Rebuild every page from src/index.html into the repo folder.
# usage: tools/rebuild.sh [BASE_URL] [public] [api]
set -e
R="$(cd "$(dirname "$0")/.." && pwd)"
BASE="${1:-https://aeroassistindustries.github.io/saffra-staging/}"; shift || true
T="$(mktemp -d)"; mkdir -p "$T/src" "$T/out"
cp "$R/src/index.html" "$T/src/index.html"
cp "$R/404.html" "$R/manifest.webmanifest" "$R/sw.js" "$T/src/"
cp -r "$R/img" "$R/fonts" "$T/src/"
SAFFRA_SRC="$T/src" python3 "$R/tools/build_pages.py" "$BASE" "$T/out" "$@"
cd "$T/out"
for f in index.html sitemap.xml robots.txt; do cp "$f" "$R/$f"; done
for d in */; do d="${d%/}"; case "$d" in img|fonts) ;; *) mkdir -p "$R/$d"; cp -r "$d/." "$R/$d/";; esac; done
rm -rf "$T"
