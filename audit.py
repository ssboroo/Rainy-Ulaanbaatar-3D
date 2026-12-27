"""Independent Overture height audit. Never silently replace mapped geometry."""
from overturemaps import core
from pathlib import Path
from shapely import from_wkb,STRtree
from shapely.geometry import Polygon
from shapely.ops import transform
import pyarrow.parquet as pq
from pyproj import Transformer
import json,subprocess,csv,os
db=json.load(open('Central.json',encoding='utf8'))
features=[r for r in db['objects'] if r['kind']=='Building']
polys=[Polygon(r['xy'][:r['ends'][0]]).buffer(0) for r in features]
index=STRtree(polys)
project=Transformer.from_crs(4326,32648,always_xy=True)
def local(x,y):
    a,b=project.transform(x,y)
    return a-db['origin'][0],b-db['origin'][1]
bbox=core.BBox(106.903,47.908,106.932,47.929)
release=os.environ.get('OVERTURE_RELEASE') or core.get_latest_release()
paths=core._get_files_from_stac('buildings','building',bbox,release)
if not paths: raise RuntimeError('No Overture STAC match')
matches={}
for key in paths:
    bucket,path=key.split('/',1)
    assert bucket=='overturemaps-us-west-2'
    f=Path('.cache')/Path(path).name
    if not f.exists():
        tmp=f.with_suffix('.partial')
        subprocess.run(['curl','-fsSL','--retry','2','-o',str(tmp),f'https://{bucket}.s3.us-west-2.amazonaws.com/{path}'],check=True)
        pq.ParquetFile(tmp)
        tmp.replace(f)
    for batch in pq.ParquetFile(f).iter_batches(batch_size=32768,columns=['bbox','height','num_floors','geometry','id']):
        import pyarrow.compute as pc
        bounds=batch.column('bbox')
        for field,value,test in [('xmin',bbox.xmax,pc.less),('xmax',bbox.xmin,pc.greater),('ymin',bbox.ymax,pc.less),('ymax',bbox.ymin,pc.greater)]:
            mask=test(bounds.field(field),value)
            if field=='xmin': keep=mask
            else: keep=pc.and_(keep,mask)
        for row in batch.filter(keep).to_pylist():
            if not (row['height'] or row['num_floors']):continue
            g=transform(local,from_wkb(row['geometry'])).buffer(0)
            for i in index.query(g):
                a=polys[i].intersection(g).area
                score=a/(polys[i].area+g.area-a)
                if score>=.8 and score>matches.get(i,(0,))[0]:
                    matches[i]=(score,row)
with open('HeightAudit.csv','w',newline='') as fp:
    out=csv.writer(fp)
    out.writerow(['osm','source','model_m','iou','release','overture','height_m','floors'])
    for i,(score,row) in sorted(matches.items()):
        r=features[i]
        out.writerow([r['id'],r['source'],r['height'],round(score,3),release,row['id'],row['height'],row['num_floors']])
print(release,len(matches),'height or floor matches;',sum(features[i]['source']=='estimate' for i in matches),'estimated candidates')
