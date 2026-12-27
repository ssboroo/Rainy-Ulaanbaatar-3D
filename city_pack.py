from pathlib import Path
import json,zipfile,hashlib
root=Path('metro')
tiles=sorted((root/'tiles').glob('*.glb'))
reports={}
for f in [*tiles,*root.glob('*.glb')]:
    r=json.load(open(str(f)+'.report.json'))['issues']
    assert not r['numErrors'] and not r['numWarnings'],f
    reports[str(f.relative_to(root))]=[r['numErrors'],r['numWarnings']]
assert len(reports)==30 and len(tiles)==25
(root/'QA.json').write_text(json.dumps(dict(columns=['errors','warnings'],reports=reports),indent=2))
common=[Path(f) for f in ['METRO.md','ATTRIBUTION.md','TREE-LICENSE.md','Central.json']]+sorted((root/'data').glob('*'))+[root/'QA.json']
def pack(name,files):
    with zipfile.ZipFile(name+'.zip','w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        checks=[]
        for p in files:
            path=str(p.relative_to(root)) if root in p.parents else str(p)
            checks.append(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+path)
            z.write(p,path)
        z.writestr('SHA256SUMS.txt','\n'.join(checks)+'\n')
    with zipfile.ZipFile(name+'.zip') as z:
        for line in z.read('SHA256SUMS.txt').decode().splitlines():
            digest,f=line.split('  ',1)
            assert hashlib.sha256(z.read(f)).hexdigest()==digest
        print(name,len(checks),'verified',flush=True)
pack('Rainy-UB-100-Blender',common+sorted(root.glob('*.blend'))+sorted(root.glob('*.png')))
pack('Rainy-UB-100-GLB',common+tiles+sorted(root.glob('*.glb')))
