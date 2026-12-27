# Rainy Ulaanbaatar 3D • Central 03

Сүхбаатарын талбай орчмын 2 × 2 км загвар. Blender 4.3.2 дээр Central.blend файлыг нээгээд
Numpad 0 дарж камерын өнцгөөр харна. Rendered горимд 1-р кадр өдрийн, 2-р кадр
бүрэнхийн гэрэлтүүлэгтэй. F12 товчоор зураг гаргана.

| File | Use |
| --- | --- |
| Central.blend | Editable scene, four linked canopy meshes, nine embedded 512 px maps and two lighting presets |
| Central.glb | Daytime with trees and textured surfaces |
| Stream.glb | Compressed daytime version for Meshopt enabled viewers |
| Lite.glb | Original Central 02 low-detail geometry without trees or PBR |
| Central.json | Projected map and elevation data, origin in UTM 48N |
| District.png / Dusk.png / Grove.png | Rendered camera samples |
| Textures | Three sets of base color, OpenGL normal, roughness and displacement maps. Displacement is supplied separately. |
| QA.txt / SHA256SUMS.txt | Mesh counts, validation results, file integrity |

To change an individual tree without affecting its family, select it and make its mesh single user.
The 963 locations are from OSM. Tree heights, species and occupied windows are artistic choices.
The 333 street lamps have emissive heads. Lighting is illustrative, without a measured illumination model.
Automated checks compare 1,558 building IDs including multipart records. Triangle counts are for stored
mesh data, before instancing. Map coverage and building height limits from Central 02 still apply.
Only 32 buildings have detailed procedural facades. 1,068 heights are estimated.
Keep ATTRIBUTION.md, TREE-LICENSE.md and the machine-readable data with redistributions.
