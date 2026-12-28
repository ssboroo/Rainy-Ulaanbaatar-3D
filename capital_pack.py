from pathlib import Path
import zipfile,hashlib,json
root=Path('capital')
files=[Path(f) for f in ['CAPITAL.md','METRO.md','ATTRIBUTION.md','TREE-LICENSE.md','Central.json','capital/districts.json']]
files+=sorted((root/'data').glob('*'))+sorted(Path('metro/data').glob('*'))
def pack(label,extras):
    target=Path('Rainy-UB-'+label+'.zip')
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=2) as z:
        checks=[]
        for f in files+extras:
            name=f.name if f in extras else str(f)
            mode=zipfile.ZIP_STORED if f.suffix in ('.blend','.png','.npz') else zipfile.ZIP_DEFLATED
            z.write(f,name,compress_type=mode,compresslevel=2 if mode else None)
            with open(f,'rb') as h:checks.append(hashlib.file_digest(h,'sha256').hexdigest()+'  '+name)
        z.writestr('SHA256SUMS.txt','\n'.join(checks)+'\n')
    with zipfile.ZipFile(target) as z:
        for line in z.read('SHA256SUMS.txt').decode().splitlines():
            sha,name=line.split('  ',1)
            with z.open(name) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha
    print(target,target.stat().st_size,'verified',flush=True)
import sys
if __name__=='__main__':
    choices={'Blender':[root/'Rainy-UB-All.blend',root/'All.png',root/'Urban.png'],'GLB':[root/'Rainy-UB-All.glb'],'Parts':[Path('metro/Rainy-UB-100.glb')]+sorted((root/'tiles').glob('D?.glb'))}
    for key in sys.argv[1:] or choices:pack(key,choices[key])
