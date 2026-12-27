#!/usr/bin/env bash
# Upgrade an unpacked Central 02 scene or the output of build.sh.
set -euo pipefail
cd "$(dirname "$0")"
for source in Central.blend Central.json Lite.glb; do
  test -s "$source" || { echo "Missing $source. Run bash build.sh first." >&2; exit 1; }
done
mkdir -p .cache/pbr
rev=8b407c5f54c63415d3c180255ff3d35b8b10f9b9
src=".cache/Mapsynth-$rev"
if [[ ! -f "$src/Cargo.toml" ]]; then
  curl -fsSL --retry 2 "https://codeload.github.com/xirtus/Mapsynth/zip/$rev" -o .cache/mapsynth.zip
  unzip -qo .cache/mapsynth.zip -d .cache
  src=$(find .cache -maxdepth 1 -type d -iname "mapsynth-$rev" -print -quit)
fi
out="$PWD/.cache/pbr"
(
  cd "$src"
  cargo build --locked --bin mapsynth
  for name in grass_ground asphalt_01 cobblestone_square; do
    target/debug/mapsynth preset "$name" --size 512 --out "$out/$name"
  done
)
node trees.mjs
blender -b Central.blend --python-exit-code 1 -P landscape.py
bash qa03.sh
python release03.py
