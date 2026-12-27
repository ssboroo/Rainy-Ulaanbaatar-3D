#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
cp Lite.glb Central.json v3/
cd v3
mkdir -p .cache
bin=../node_modules/.bin/gltf-transform
python ../terrain_tangents.py
"$bin" dedup Central.glb .cache/web.glb
"$bin" meshopt .cache/web.glb Stream.glb
"$bin" copy Stream.glb .cache/check.glb
python ../verify.py |tee QA.txt
node ../validate.cjs Central.glb Lite.glb Stream.glb .cache/check.glb |tee -a QA.txt
blender -b Central.blend --python-exit-code 1 -P ../validate-landscape.py |grep 'LANDSCAPE OK' |tee -a QA.txt
