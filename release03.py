"""Package only verified public-facing asset files, no previous backups or source downloads."""
from pathlib import Path
import hashlib,zipfile
files=[Path('v3')/f for f in 'Central.blend Central.glb Lite.glb Stream.glb Central.json District.png Dusk.png Grove.png QA.txt'.split()]
files.extend(map(Path,['CENTRAL-03.md','ATTRIBUTION.md','TREE-LICENSE.md']))
assert 'LANDSCAPE OK' in Path('v3/QA.txt').read_text()
target=Path('Rainy-UB-Central-03.zip')
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
    for f in files:z.write(f,f.name)
    for tex in sorted(Path('.cache/pbr').glob('*/*_512.png')):
        z.write(tex,'Textures/'+tex.name)
    z.writestr('SHA256SUMS.txt',''.join(hashlib.sha256(z.read(n)).hexdigest()+'  '+n+'\n' for n in z.namelist()))
