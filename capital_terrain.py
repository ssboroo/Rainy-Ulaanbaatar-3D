"""Prepare a shared 100 m grid. GLO-30 elevations in metres relative to the core."""
import numpy as np,rasterio,json
from pyproj import Transformer
from pathlib import Path
import shapely as sh
from shapely.geometry import shape
root=Path('capital/data')
bounds=json.load(open(root/'boundaries.json'))
city=shape(bounds['270090']['geometry'])
db=json.load(open('metro/data/terrain.json'))
E,N=db['origin'];tr=Transformer.from_crs(32648,4326,always_xy=True)
x0,y0,x1,y1=city.bounds
xs=np.arange(np.floor(x0/100)-3,np.ceil(x1/100)+4)*100
ys=np.arange(np.floor(y0/100)-3,np.ceil(y1/100)+4)*100
X,Y=np.meshgrid(xs,ys)
lon,lat=tr.transform(X+E,Y+N)
Z=np.full_like(X,np.nan)
for name in ['ub','47_00_E107','47_00_E108','48_00_E106','48_00_E107']:
    with rasterio.open('.cache/'+name+'.tif') as f:
        w,s,e,n=f.bounds
        ix=(lon>=w)&(lon<e)&(lat>s)&(lat<=n)
        a,b=rasterio.transform.rowcol(f.transform,lon[ix],lat[ix])
        Z[ix]=f.read(1)[a,b]-db['z0']
assert np.isfinite(Z[sh.contains_xy(city.buffer(180),X,Y)]).all()
Z=np.nan_to_num(Z)
for j in range(0,201,2):
    for i in range(0,201,2):
        Z[int((j*50-5000-ys[0])/100),int((i*50-5000-xs[0])/100)]=db['grid'][j][i]
print(xs[0],ys[0],Z.min(),Z.max())
np.savez_compressed(root/'surface.npz',z=Z.round(2).astype('f4'),x=xs[0],y=ys[0],origin=db['origin'],datum=db['z0'])
