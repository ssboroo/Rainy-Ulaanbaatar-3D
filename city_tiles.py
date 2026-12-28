"""Bake independently loadable 2 km GLBs. Coordinates east/up/south relative to Sukhbaatar Square."""
from pathlib import Path
import numpy as np, math,json,struct,collections,concurrent.futures
from shapely.geometry import Polygon,box
import mapbox_earcut as ear
root=Path('metro')
grid=json.load(open(root/'data/terrain.json'))['grid']
def z(x,y):
    u,v=[min(200,max(0,(a+5000)/50)) for a in (x,y)]
    i,j=min(199,int(u)),min(199,int(v));u-=i;v-=j
    return ((1-max(u,v))*grid[j][i]+min(u,v)*grid[j+1][i+1]+max(u-v,0)*grid[j][i+1]+max(v-u,0)*grid[j+1][i])
palette=dict(Earth='BDA98C',Meadow='879B66',Felt='FAEBD0',Crown='A03920',Belt='344C64',Timber='885C42',Iron='536570',Ochre='B47B44',Brick='B3664D',Stone='DCCCB5',Ivory='EFDFCB',Slate='526979',Copper='A64E38',Roof='888A8E',Tile='416E78',Road='52545A',Lane='958574',Rail='332F29',Water='498B9D',Leaf='678953',Glass='2D5369')
def glb(tile,meshes):
    doc=dict(asset={'version':'2.0','generator':'Rainy UB 04','copyright':'© OpenStreetMap contributors • ODbL 1.0 | modified Copernicus DEM, see ATTRIBUTION.md'},scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
    binary=bytearray()
    def add(arr,typ):
        pos=typ=='VEC3'
        item=dict(bufferView=len(doc['bufferViews']),componentType=5126 if pos else 5125,count=len(arr),type=typ)
        if pos:item.update(min=arr.min(axis=0).tolist(),max=arr.max(axis=0).tolist())
        doc['accessors'].append(item)
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(binary),byteLength=arr.nbytes,target=34962 if pos else 34963))
        binary.extend(arr.tobytes())
        return len(doc['accessors'])-1
    for name,(vs,fs) in meshes.items():
        if not fs:continue
        col=palette[name];rgb=[(int(col[i:i+2],16)/255)**2.2 for i in [0,2,4]]
        m=len(doc['materials'])
        doc['materials'].append(dict(name='UB '+name,doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=rgb+[1],metallicFactor=0,roughnessFactor=.83)))
        p=np.asarray(vs,dtype='<f4')[:,[0,2,1]];p[:,2]*=-1
        idx=np.asarray(fs,dtype='<u4').ravel()
        assert np.isfinite(p).all() and idx.max()<len(p)
        doc['meshes'].append(dict(name=tile+' '+name,primitives=[dict(attributes={'POSITION':add(p,'VEC3')},indices=add(idx,'SCALAR'),material=m)]))
        doc['nodes'].append(dict(name=tile+' '+name,mesh=m))
        doc['scenes'][0]['nodes'].append(m)
    doc['buffers']=[dict(byteLength=len(binary))]
    h=json.dumps(doc,separators=(',',':')).encode();h+=b' '*(-len(h)%4)
    (root/'tiles'/(tile+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(h)+len(binary),len(h),b'JSON')+h+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
def bake(path, surface=None):
    tile=path.stem
    meshes=collections.defaultdict(lambda:([],[]))
    def face(m,p,idx=None):
        v,f=meshes[m];n=len(v);v.extend(p)
        if idx is None:f.extend((n,n+i,n+i+1) for i in range(1,len(p)-1))
        else:f.extend((n+idx[i],n+idx[i+1],n+idx[i+2]) for i in range(0,len(idx),3))
    def band(m,a,b):
        v,f=meshes[m];n=len(v);L=len(a);v.extend(a);v.extend(b)
        for k in range(L):
            i=n+k;j=n+(k+1)%L;f.extend([(i,j,j+L),(i,j+L,i+L)])
    if surface is not None:
        surface(tile,face)
    else:
        x0,y0=[int(u)*2000-5000 for u in tile]
        for x in range(x0,x0+2000,50):
            for y in range(y0,y0+2000,50):
                face('Earth' if z(x,y)<58 else 'Meadow',[(a,c,z(a,c)) for a,c in [(x,y),(x+50,y),(x+50,y+50),(x,y+50)]])
    for line in open(path):
        k,id,p,e=json.loads(line)
        if k=='ger':
            x,y=p[0];h=z(x,y)+.12
            def ring(r,l):
                return [(x+math.cos(i*math.pi/6)*r,y+math.sin(i*math.pi/6)*r,h+l) for i in range(12)]
            band('Felt',ring(e,-.65),ring(e,1.61))
            band('Belt',ring(e*1.01,1.34),ring(e*1.01,1.46))
            band('Felt',ring(e*1.045,1.61),ring(.61,2.65))
            band('Crown',ring(.62,2.65),ring(.5,2.77));face('Glass',ring(.5,2.77))
            face('Ochre',[(x+a,y-e-.04,h+c) for a,c in [(-.52,0),(.52,0),(.52,1.55),(-.52,1.55)]])
            continue
        if k=='building':
            idx,height,src,b=e; zs=[z(*q) for q in p];top=sum(zs)/len(zs)+height
            wall=['Stone','Ivory','Stone','Brick','Ivory'][id%5]
            roof=['Copper','Slate','Tile','Roof','Roof'][id%5]
            upper=[(x,y,top) for x,y in p]
            band(wall,[(x,y,min(zs)-.5) for x,y in p],upper)
            if len(p)==4 and height<=7:
                cx,cy=[sum(c)/4 for c in zip(*p)]
                for u,w in zip(upper,upper[1:]+upper[:1]):face(roof,[u,w,(cx,cy,top+1.35)])
            else:face(roof,upper,idx)
            continue
        if k in ('green','lake'):
            poly=Polygon(p).buffer(0)
            a,b,c,d=poly.bounds
            for u in range(math.floor(a/25),math.ceil(c/25)):
                for v in range(math.floor(b/25),math.ceil(d/25)):
                    piece=poly.intersection(box(u*25,v*25,u*25+25,v*25+25))
                    if piece.geom_type!='Polygon' or piece.area<.4:continue
                    pts=list(piece.exterior.coords)[:-1]
                    if not piece.exterior.is_ccw:pts.reverse()
                    idx=ear.triangulate_float64(np.array(pts),np.array([len(pts)],dtype='uint32')).tolist()
                    face('Leaf' if k=='green' else 'Water',[(x,y,z(x,y)+.16) for x,y in pts],idx)
            continue
        for (x,y),(a,b) in zip(p,p[1:]):
            length=math.hypot(a-x,b-y)
            if length<.06:continue
            steps=math.ceil(length/12)
            dx,dy=(a-x)/length,(b-y)/length
            for j in range(steps):
                X,Y=x+j*(a-x)/steps,y+j*(b-y)/steps
                A,B=x+(j+1)*(a-x)/steps,y+(j+1)*(b-y)/steps
                if k=='fence':
                    lower=z(X,Y);upper=z(A,B)
                    face(['Timber','Iron','Timber','Ochre'][id%4],[(X,Y,lower-.28),(A,B,upper-.28),(A,B,upper+e),(X,Y,lower+e)])
                else:
                    m='Water' if k=='river' else 'Rail' if k=='rail' else 'Lane' if e<4 else 'Road'
                    off={'Water':.21,'Rail':.45,'Lane':.28,'Road':.39}[m]
                    corners=[(xx-dy*side*e/2,yy+dx*side*e/2) for xx,yy,side in [(X,Y,-1),(A,B,-1),(A,B,1),(X,Y,1)]]
                    face(m,[(u,v,z(u,v)+off) for u,v in corners])
    glb(tile,meshes)
    return tile,sum(len(f) for v,f in meshes.values())
if __name__=='__main__':
    (root/'tiles').mkdir(exist_ok=True)
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        for stats in pool.map(bake,sorted((root/'data').glob('*.jsonl'))):print(stats,flush=True)
