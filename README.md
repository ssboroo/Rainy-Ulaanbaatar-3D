# Rainy Ulaanbaatar 3D · Central 02

**Сүхбаатарын талбай • 2 × 2 км • 1 нэгж = 1 метр**

![Central district](preview.jpg)

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL](https://opendatacommons.org/licenses/odbl/1-0/) · Modified Copernicus DEM. See [credits and notices](ATTRIBUTION.md).

## Загвар сонгох

| File | Purpose |
| --- | --- |
| Central.blend | Засварлах эх загвар. Blender 4.3.2 дээр туршсан. |
| Central.glb | Бүрэн дүрслэл, 783,686 гурвалжин. |
| Lite.glb | Мод, фасадын жижиг хэсэг, шонг хассан 80,004 гурвалжинтай хувилбар. |
| Stream.glb | Веб хувилбар. EXT_meshopt_compression дэмждэг тоглуулагч шаардлагатай. |
| Central.json | Хотын өгөгдөл, зам, гадарга, гарц, шонгийн координат. |
| QA.txt | Экспорт ба шалгалтын үр дүн. |

![Facade sample](detail.jpg)

Open the Blender file in camera view (Numpad 0). Search by OSM way or relation ID. Simple building shells
have custom properties. For detailed buildings the source shell is hidden, and a facade carries its ID.
Generated pieces share grammar_source. Ordinary window panels are grouped by 500 m cell, so move the shell
and re-generate panels together. North is Blender +Y or GLB −Z. The terrain origin is the central sample,
with absolute elevation stored on the scene. Horizontal CRS is EPSG:32648, origin 643258.227 E, 5309065.864 N.

## Build from scratch

Use a dedicated empty checkout. Builds overwrite generated files. Linux or WSL with Bash, curl, unzip,
GDAL (ogr2ogr, OSM and GeoPackage drivers), Python 3.12, Node 24, npm and Blender on PATH.
Allow several GB of scratch space. All six integrations run locally after downloads.

~~~bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
npm install
bash build.sh
~~~

For the exact map snapshot copy Central.json from the asset package into the checkout and run
`bash build.sh --scene-only` after setup. This skips new map downloads and the Overture audit.
The Blender add-ons still download on first use. Set DETAIL_COUNT=64 to regenerate more eligible
four-sided buildings. Default is 32. Higher settings increase memory and render time. New data
may change the featured block and the counts. Edit detail.py to reframe that camera.

## Integration map

1. [DEM Stitcher](https://github.com/ACCESS-Cloud-Based-InSAR/dem-stitcher) reads the local GLO-30 tile. A percentile filter and smoothing reduce roof artifacts. Surface polygons are cut along terrain triangles.
2. [Overture Maps](https://github.com/OvertureMaps/overturemaps-py) indexes building parquet by STAC. The local HeightAudit.csv reports height/floor matches at footprint IoU ≥ 0.8. This is an advisory audit. It does not change or redistribute third-party building attributes in the model.
3. [MOSAIQ](https://github.com/TUMFTM/MOSAIQ-OpenStreetMap-to-Blender-Add-On) builds zebra meshes aligned to nearby mapped roads. Rainy generates lamp geometry at mapped nodes.
4. [Building Grammar](https://github.com/p-schulz/osm_building_grammar) generates residential-style details for selected rectangular shells. The style is illustrative.
5. [glTF Transform](https://github.com/donmccurdy/glTF-Transform) deduplicates and compresses the streaming tier with Meshopt, then decodes a QA copy.
6. [Khronos Validator](https://github.com/KhronosGroup/glTF-Validator) checks exports and decoded geometry. Native validation cannot inspect compressed payloads directly. verify.py compares building ID multisets and limits triangle loss to 1%.

## Snapshot and limits

1,558 building meshes from 1,557 original IDs. 20 heights from height tags, 469 from floor counts, 1,068 estimates,
one artistic palace override. 963 tree points, 230 crossings and 333 lamp points. The 100 m terrain grid is a
smoothed surface approximation. Broad buildings have level bases, so check for gaps on slopes. Roads and bridges
remain simplified. Windows, entrances, colors and crossing markings are illustrative. Inspect close-ups before
production. This is a central district visualization, not a survey. Public source code and example renders are
kept separate from downloadable asset packages. Update the source notices when changing the data snapshot.
