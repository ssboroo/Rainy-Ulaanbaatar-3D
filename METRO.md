# Rainy Ulaanbaatar 3D · Metro 04

## Нээх заавар

**Rainy-UB-100.blend** файлыг Blender 4.3.2 эсвэл түүнээс хойших хувилбараар нээнэ.
Камерын өнцгийг Numpad 0 дарж харна. 1-р кадрт өдөр, 2-р кадрт төвийн гэрэлтүүлэг асна.
Outliner дотор UB • 00–44 бүлгүүдийг унтрааж шаардлагатай хэсгээ үлдээнэ.
Төвийн 22-р хэсэг нь Central 03 загвар дээр үндэслэсэн бөгөөд өөрийн нэртэй бүлгүүдтэй.

**Rainy-UB-100.glb** нь өдрийн загвар. Хөнгөн ажиллуулах бол tiles хавтаснаас шаардлагатай
хэсгүүдийг ижил координатад нэг нэгээр нь импортлоно. Нэгдсэн GLB-тэй давхар оруулах хэрэггүй.
BlueSky.glb ба Shangri-La.glb нь хот доторх байршлаа хадгалсан. Харагдахгүй бол импортолсон
объектуудыг сонгоод Numpad цэг дарна. Ger.glb, FenceGate.glb нь тусдаа жишиг объектууд.
GerKit.blend-д ойрын дүрслэлийн гэр ба хашаа хамт бий.

## Scale and coverage

10,000 m × 10,000 m centered on UTM 48N (EPSG:32648) E 643258.227, N 5309065.864.
Each tile spans 2 km. The first digit increases eastward and the second northward.
Blender axes are east, north, up. GLB axes are east, up, south. One unit is one metre.
Features are assigned by their mean vertex position. Long roads, rivers and fences may extend into
adjoining cells. Load neighbors for continuity. Terrain meets the central boundary on a 50 m grid.

The central 4 km² retain 1,558 building components. The outer 96 km² include 66,963 building
records, 13,078 stylized ger instances and 39,360 fence or wall polylines. These are modeled
records from a 2026-12-26 OSM snapshot, not official counts or verified parcel boundaries.
Ger classification requires a mapped ger/yurt tag, 9–85 m² area and circularity over 0.69.
Outer geometry is grouped by material and cell. Whole ways are used, so complex relations,
interior openings, grade separations and some roads are simplified. Minor terrain intersections
are possible. This visualization is unsuitable for surveying or engineering.

Blue Sky and Shangri-La replace seven prior massing components. Curtain walls, profiles, podiums,
hotel floor counts, rooftop plant and trim are artistic interpretations, not measured drawings.
The repeating low-poly ger design includes felt walls, bands, door and roof ring. The separate
close-up kit has ornamental doors, flue, straps and gate. The kit is not repeated across the city.
Keep ATTRIBUTION.md, TREE-LICENSE.md and the map database with your copy.

## Rebuild

Use Blender 4.3.2, Python 3.12, Bash, curl and Node 24. Install requirements.txt and npm dependencies.
Start with the unmodified Central 03 asset at v3/Central.blend and its Central.json in the
repository root. Alternatively follow the earlier base and upgrade builds in README.md.
Run `bash metro.sh` for fresh outer OSM data. The snapshot build uses `bash metro.sh --snapshot`
with the included data/ folder copied to metro/data/. Fresh builds may differ. Update source credits
when changing the source date. The tiles include all geometry for daytime viewing. SHA256SUMS.txt
covers the contents of each archive.
