# Rainy Ulaanbaatar 3D • Central district

Map data © OpenStreetMap contributors, available under the Open Database License 1.0.
https://www.openstreetmap.org/copyright
https://opendatacommons.org/licenses/odbl/1-0/

Source extract provided by Geofabrik, https://download.geofabrik.de/asia/mongolia.html
Snapshot used for the first build: 2026-12-26 21:21:21 UTC.
PBF SHA-256: 453be34bec0110dc98a8277a820383d00f06cc2dede759d49a493f7348ad087a

Central.json is the machine-readable derivative database provided under ODbL 1.0.
It contains the clipped, simplified, triangulated map, estimated dimensions and grouped land features.
Coordinates in metres, east and north relative to EPSG:32648 (643258.227, 5309065.864).
Building IDs use w for a way or r for a relation. Footprints can split at the boundary.
Keep this credit and the data with redistributions. Display the map credit with public views.
Do not impose exclusive rights or further restrictions on ODbL data. Database rights may also
apply to extractable map data in the scene files. No exclusive buyer license is included.
No satellite imagery, Google models, third-party textures or OpenCities binaries are bundled.

## Central 02 additions

Terrain produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

The filtered elevation grid has separate Copernicus terms. Keep the attribution with the terrain and public images.
[Copernicus DEM data and licence](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM).
Tile N47 E106 SHA-256 b057f2295a2efc4aa719bda792fc1cac41670c8e9036f7da62fddff426407a61.
The ODbL declaration above applies to the OSM database, not the independently sourced terrain.

Procedural Building Grammar (FZI Forschungszentrum Informatik) and MOSAIQ OSM VR (Tobias Herbst, Technical University of Munich) were called as external Apache-2.0 tools. No third-party addon code is bundled with these exports. The audit used Overture Maps Foundation buildings, release 2026-12-16.0, separately from the model. The audit file remains local.

## Central 03 landscape

Generated with [ProcThreeTree](https://github.com/SamG-Coder/ProcThreeTree) v2.30.0,
Copyright (c) 2026 SamG-Coder and contributors. Keep TREE-LICENSE.md with the trees.
Rainy simplifies stems and clusters the leaf positions into low-poly crowns.
Species and lighting choices are for visualization.
The surface maps were generated with the unmodified [MapSynth CLI](https://github.com/xirtus/Mapsynth/tree/8b407c5f54c63415d3c180255ff3d35b8b10f9b9)
(MPL-2.0), using asphalt_01, cobblestone_square and grass_ground. No MapSynth executable or source is bundled.

## Metro 04

Data under data/*.jsonl: © OpenStreetMap contributors, ODbL 1.0, same Mongolia extract as Central 01.
Each record contains [feature type, OSM way number, local coordinates in metres, parameters].
The additional terrain.json uses the same modified Copernicus WorldDEM-30 source as Central 02.
The central JSON preserves its original building records. Seven landmark design overrides are
documented in METRO.md and city_landmarks.py. Map data and elevations have separate source terms.

## Capital 05

Outer district data © OpenStreetMap contributors, ODbL 1.0. Mongolia PBF via Geofabrik, same snapshot and SHA-256 as above. OSM relation 270090 and nine administrative subdivisions.
Additional elevation tiles N47 E107, N47 E108, N48 E106, N48 E107 plus the existing N47 E106.
Terrain produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.
The independent DEM layers keep their source terms. The map layers keep their ODbL terms.
