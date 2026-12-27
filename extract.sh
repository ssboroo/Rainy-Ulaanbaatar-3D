#!/bin/bash
set -eu
ogr2ogr -f GPKG -spat 106.887 47.898 106.948 47.940 -t_srs EPSG:32648 -overwrite ub.gpkg "$1" multipolygons lines points
for layer in multipolygons lines points; do
 ogr2ogr -f GeoJSON -overwrite "$layer.json" ub.gpkg "$layer"
done
