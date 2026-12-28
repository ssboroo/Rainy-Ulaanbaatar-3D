"""Generate exact clipped terrain cells and the outer built environment per district."""
import json,math,concurrent.futures
from pathlib import Path
import numpy as np,shapely as sh,mapbox_earcut as ear
from shapely.geometry import shape,box
import city_tiles as model
root=Path('capital')
model.root=root
model.palette.update(Ridge='6D885E',Hill='93A66B',Valley='AEAC7D',Forest='4F785E',High='849579')
src=np.load(root/'data/surface.npz')
grid=src['z'].tolist()
X,Y=int(src['x']),int(src['y'])
def z(x,y):
    u,v=(x-X)/100,(y-Y)/100
    i,j=int(u),int(v);u-=i;v-=j
    return ((1-max(u,v))*grid[j][i]+min(u,v)*grid[j+1][i+1]+max(u-v,0)*grid[j][i+1]+max(v-u,0)*grid[j+1][i])
model.z=z
areas=json.load(open(root/'data/boundaries.json'))
def terrain(tile,face):
    area=shape(areas[str(14669140+int(tile[1:]))]['geometry']).difference(box(-5000,-5000,5000,5000))
    sh.prepare(area)
    a,b,c,d=area.bounds
    count=0
    for x in range(math.floor(a/100)*100,math.ceil(c/100)*100,100):
        yy=np.arange(math.floor(b/100)*100,math.ceil(d/100)*100,100)
        cells=sh.box(x,yy,x+100,yy+100)
        inside=sh.covers(area,cells)
        for j in np.nonzero(sh.intersects(area,cells))[0]:
            y=int(yy[j]);ix=(x-X)//100;iy=(y-Y)//100
            h=grid[iy][ix]
            color='Valley' if h<45 else 'Hill' if h<130 else 'Ridge' if h<255 else 'Forest' if h<555 else 'High'
            if inside[j]:
                face(color,[(x,y,h),(x+100,y,grid[iy][ix+1]),(x+100,y+100,grid[iy+1][ix+1]),(x,y+100,grid[iy+1][ix])])
                count+=10000
            else:
                for poly in sh.get_parts(area.intersection(cells[j])):
                    if poly.geom_type!='Polygon' or poly.area<.01:continue
                    points=list(poly.exterior.coords)[:-1]
                    if not poly.exterior.is_ccw:points.reverse()
                    ids=ear.triangulate_float64(np.array(points),np.array([len(points)],dtype='uint32')).tolist()
                    if ids:face(color,[(u,v,z(u,v)) for u,v in points],ids);count+=poly.area
    assert abs(count-area.area)<2,(count,area.area)
def bake(i):
    return model.bake(root/'data'/f'D{i}.jsonl',terrain)
if __name__=='__main__':
    (root/'tiles').mkdir(exist_ok=True)
    with concurrent.futures.ProcessPoolExecutor(3) as pool:
        for stats in pool.map(bake,[7,0,1,2,3,4,5,6,8]):print(stats,flush=True)
