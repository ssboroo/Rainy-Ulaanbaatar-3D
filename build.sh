#!/usr/bin/env bash
# Run in a clean checkout. The working files and output names are regenerated.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p .cache/addons
get_addon(){
    local dest=".cache/addons/$1" repo="$2" rev="$3"
    if [[ ! -f "$dest/.revision" || "$(cat "$dest/.revision")" != "$rev" ]]; then
        local stage
        stage=$(mktemp -d .cache/install.XXXXXX)
        curl -fsSL --retry 2 "https://codeload.github.com/$repo/zip/$rev" -o "$stage/src.zip"
        unzip -qo "$stage/src.zip" -d "$stage"
        mkdir -p "$dest"
        cp -R "$stage/${repo##*/}-$rev/." "$dest/"
        echo "$rev" > "$dest/.revision"
    fi
}
get_addon procedural_building_grammar p-schulz/osm_building_grammar 81f1b50eae048645b2e620056a7cb2c84709bcfa
get_addon mosaiq TUMFTM/MOSAIQ-OpenStreetMap-to-Blender-Add-On f73d030aecd3289007472a887d78aae2e74b6ea0
fetch(){
    if [[ ! -s "$1" ]]; then
        curl -fSL --retry 2 "$2" -o "$1.partial"
        mv "$1.partial" "$1"
    fi
}
if [[ "${1:-}" != --scene-only ]]; then
    fetch .cache/mongolia.pbf https://download.geofabrik.de/asia/mongolia-latest.osm.pbf
    tile=Copernicus_DSM_COG_10_N47_00_E106_00_DEM
    fetch .cache/ub.tif "https://copernicus-dem-30m.s3.amazonaws.com/$tile/$tile.tif"
    bash extract.sh .cache/mongolia.pbf
    python enrich.py
    python audit.py
fi
python -c "import json; assert 'grid' in json.load(open('Central.json',encoding='utf8'))"
blender -b --python-exit-code 1 -P studio.py
blender -b Central.blend --python-exit-code 1 -P detail.py
node_modules/.bin/gltf-transform dedup Central.glb .cache/web.glb
node_modules/.bin/gltf-transform meshopt .cache/web.glb Stream.glb
node_modules/.bin/gltf-transform copy Stream.glb .cache/check.glb
python verify.py | tee QA.txt
node validate.cjs Central.glb Lite.glb Stream.glb .cache/check.glb | tee -a QA.txt
python pack.py
