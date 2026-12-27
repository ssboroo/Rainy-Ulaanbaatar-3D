# Rainy Ulaanbaatar 3D
**CENTRAL 01** · 2 × 2 km · 1 unit = 1 m · Blender 4.3 / glTF 2.0

![Urban model looking north across Sukhbaatar Square](preview.jpg)

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)

Сүхбаатарын талбай орчмын хотын төвийг засварлах боломжтой 3D макет.
Газрын зураг, танилцуулга, хотын ерөнхий дүрслэлд зориулсан эхний хувилбар.
Борлуулалтын бэлэн файлуудыг энэ нийтийн репод хадгалахгүй.

## Asset guide

| Output | Use |
| --- | --- |
| Central.blend | Editable building masses and 16 spatial groups for detail, materials and a lit orthographic camera |
| Central.glb | Full district with mapped trees, procedural facade panels and a stylized palace entrance |
| Lite.glb | Same buildings and streets without trees or window panels |
| Central.json | Attributed derivative map database, required for rebuilding |
| District.png / Overview.png | Close and wide camera renders |

In Blender select a building and inspect Object Properties → Custom Properties.
Search by OSM ID or Mongolian name. Each building has its own local origin.
Facade panels are batched by 500 m cell. Hide **Facade detail** before moving a building,
or change its record and rebuild. Cells group by mean vertex position, so buildings can cross cell boundaries.
Blender uses Z up and north along +Y. GLB uses Y up and north along −Z.

## Build locally

Use Bash, GDAL with OSM and GPKG drivers, Python 3.12 and Blender 4.3 on PATH.
Download [Mongolia PBF](https://download.geofabrik.de/asia/mongolia-latest.osm.pbf) to the project root.
Run in a fresh working directory. Generated files are replaced.

~~~bash
python -m pip install -r requirements.txt
bash extract.sh mongolia-latest.osm.pbf
python prepare.py
blender -b --python-exit-code 1 -P studio.py
python verify.py
~~~

With the supplied Central.json start at the Blender command. The builder directly reads
OSM geometry so there is no web viewer dependency. Update ATTRIBUTION.md with the source date
and checksum if rebuilding from newer data. The verification script checks GLB framing, buffer
bounds, building IDs and triangle reduction. See [attribution](ATTRIBUTION.md) before distribution.

## Quality limits

First snapshot: 1,558 building meshes from 1,557 OSM IDs and 963 mapped tree points.
20 heights use OSM height, 469 use tagged levels × 3.25 m, 1,068 use size/type estimates,
and the palace uses an artistic override. The entrance, facade rhythm, colors, trees and road
markings are illustrative. The ground is flat, overpasses are flattened and invalid polygons
may be skipped. No surveying, address completeness, street-level realism or printability is claimed.
For close-up production, verify the featured buildings, replace estimated profiles and inspect
road intersections. Keep map credits visible and supply the derivative database with the package.
