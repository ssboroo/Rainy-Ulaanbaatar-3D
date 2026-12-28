#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p capital/{tiles,data} .cache
for ext in glb blend; do test -s "metro/Rainy-UB-100.$ext" || { echo 'Build Metro 04 first.'; exit 1; }; done
if [[ "${1:-}" != --snapshot ]]; then
  for stem in 47_00_E107 47_00_E108 48_00_E106 48_00_E107; do
    tile="Copernicus_DSM_COG_10_N${stem}_00_DEM"
    if [[ ! -s ".cache/$stem.tif" ]]; then
      curl -fsSL --retry 2 "https://copernicus-dem-30m.s3.amazonaws.com/$tile/$tile.tif" -o ".cache/$stem.tmp"
      mv ".cache/$stem.tmp" ".cache/$stem.tif"
    fi
  done
  python capital_extract.py
  python capital_bounds.py
  python capital_features.py
  python capital_terrain.py
fi
python capital_report.py
python capital_bake.py
python capital_merge.py
python capital_check.py
node --max-old-space-size=4096 validate.cjs capital/tiles/D?.glb capital/Rainy-UB-All.glb
blender -b metro/Rainy-UB-100.blend --python-exit-code 1 -P capital_master.py
blender -b capital/Rainy-UB-All.blend --python-exit-code 1 -P capital_view.py
python capital_pack.py
