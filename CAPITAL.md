# Rainy Ulaanbaatar 3D · Capital 05

## Загвар нээх

- **Rainy-UB-All.blend** файлыг Blender 4.3.2 дээр шалгасан. Numpad 0 дарж бүх нутаг дэвсгэрийг харна. Outliner дотор D0–D8 бүлгээс объект сонгоод Numpad цэг дарж ойртуулна. Хүнд үед Solid горим ашиглаж, хэрэггүй бүлгүүдийг түр нууна.
- **Rainy-UB-All.glb** нь бүх хэсгийг нэгтгэсэн өдрийн загвар. Метрээр ажилладаг 3D программд импортлоно. Нисэх камер ашиглавал холын харах хязгаарыг 250 км-ээс дээш тохируулна.
- **Parts** багцын Rainy-UB-100.glb нь өмнөх 10 × 10 км төв, D0–D8 нь түүнээс гаднах хэсгүүд. Импортлохдоо координатыг өөрчлөхгүй. Төвтэй давхцдаг дүүргийг бүтнээр харахын тулд төвийг хамт нээнэ. Нэгдсэн загварт эдгээрийг дахин оруулах шаардлагагүй.
- Өмнөх төвийн Blue Sky, Shangri-La, гэр хороолол, мод, материал хэвээр. Төвийн гаднах загварт барилга, зам, төмөр зам, усны шугам, хашаа, гэр болон өндөршлийн гадаргыг хөнгөн геометрээр дүрсэлсэн.

| Бүлэг | Дүүрэг | Нийт талбай, км² |
|---|---|---:|
| D0 | Багануур | 624.99 |
| D1 | Багахангай | 156.39 |
| D2 | Налайх | 689.69 |
| D3 | Баянзүрх | 1232.85 |
| D4 | Сүхбаатар | 211.83 |
| D5 | Чингэлтэй | 90.64 |
| D6 | Баянгол | 25.14 |
| D7 | Сонгинохайрхан | 1202.76 |
| D8 | Хан-Уул | 501.26 |

**Нарийвчлал.** OpenStreetMap-ийн 2026-12-26-ны өгөгдөл дэх захиргааны хилээр загварчилсан. Багануур, Багахангай тусдаа харагдана. Нийт талбай нь EPSG:32648 хавтгай координатын тооцоо. Хуулийн болон кадастрын баталгаа биш. Гаднах 224,686 барилгын дүрсээс 223,435-ын өндрийг талбайгаар таамагласан. Дүүргийн хил дээр таслагдсан шугам, барилгын хэсгүүд тус тусдаа тоологддог. Газрын зурагт дутуу барилга, олон хэсэгтэй байгууламж, гүүрийн түвшин, орц, цонх зэрэг нь зөрөх боломжтой. Ногоон өнгө нь өндөршлийн ангилал бөгөөд модны бүртгэл биш.

## Coordinates and data

CRS EPSG:32648, local origin E 643258.227 N 5309065.864. Blender +X east, +Y north, +Z up, GLB +X east, +Y up, −Z north. Outer terrain sampled at 100 m, center at 50 or 100 m. Minor seam, floating or buried geometry may occur, particularly on steep slopes. OSM relation 270090 and district relations 14669140–14669148. The union of all nine district polygons matches the municipal polygon. Distances and heights are in metres. Geometry is not suitable for surveying.

capital/data stores the outer database. Each D*.jsonl row contains feature class, OSM way ID, XY positions and geometry parameters. surface.npz contains a NumPy grid of relative heights and coordinate offsets. metro/data stores the inner ring. Central.json stores the inner core before artistic landmark overrides. districts.json counts only outer features but gives both total and outer projected areas. Preserve database access and the accompanying credits when redistributing.

## Build

Start with Metro 04 generated in metro/ as described in METRO.md. With the packaged data in the project root, run `bash capital.sh --snapshot`. For a fresh build supply .cache/mn.pbf and the five DEM tiles via the base workflow and capital.sh. Use Linux, GNU split, Blender 4.3.2, Python 3.12, Node 24 and the repository dependencies. Allow memory for large meshes. The included images are direct Blender renders. Render appearance differs by viewer.
