#!/usr/bin/env bash
# Central 03 is the base. Start with a clean checkout and the matching snapshot.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p metro/{tiles,data} .cache
test -s v3/Central.blend && test -s Central.json || { echo 'See METRO.md for Central 03 prerequisites.'; exit 1; }
if [[ "${1:-}" != --snapshot ]]; then
    if [[ ! -s .cache/mn.pbf ]]; then
        curl -fLsS --retry 2 https://download.geofabrik.de/asia/mongolia-latest.osm.pbf -o .cache/mn.tmp
        mv .cache/mn.tmp .cache/mn.pbf
    fi
    if [[ ! -s .cache/ub.tif ]]; then
        tile=Copernicus_DSM_COG_10_N47_00_E106_00_DEM
        curl -fsSL --retry 2 "https://copernicus-dem-30m.s3.amazonaws.com/$tile/$tile.tif" -o .cache/ub.tif
    fi
    python city_extract.py
    python city_data.py
fi
python city_tiles.py
blender -b --python-exit-code 1 -P city_ring.py
blender -b v3/Central.blend --python-exit-code 1 -P city_landmarks.py
(cd metro/tiles && python ../../terrain_tangents.py 22.glb)
blender -b .cache/Core04.blend --python-exit-code 1 -P city_master.py
blender -b --python-exit-code 1 -P city_ger.py
python city_merge.py
node validate.cjs metro/tiles/*.glb metro/*.glb
blender -b metro/Rainy-UB-100.blend --python-exit-code 1 -P check_master.py
python city_pack.py
