from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib
files='Central.blend Central.glb Lite.glb Stream.glb Central.json District.png Overview.png Facade.png Detail.png QA.txt README.md ATTRIBUTION.md'.split()
Path('SHA256SUMS.txt').write_text(''.join(f'{hashlib.sha256(Path(p).read_bytes()).hexdigest()}  {p}\n' for p in files))
with ZipFile('Rainy-UB-Central-02.zip','w',ZIP_DEFLATED) as z:
    for p in files+['SHA256SUMS.txt']:
        z.write(p)
