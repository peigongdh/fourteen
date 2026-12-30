"""Generate portable PNG contact views directly from verified originals."""
import sys,hashlib,subprocess,json
from pathlib import Path
root=Path(sys.argv[1])
for kind,folder in [('stills','proof'),('clay','shade')]:
    d=root/folder;d.mkdir(exist_ok=True)
    for shot in sorted((root/kind).glob('*.png')):
        meta=root/'checks'/(kind+'-'+shot.stem+'.json')
        if not meta.is_file():continue
        dest=d/shot.name
        if dest.is_file() and dest.stat().st_mtime>shot.stat().st_mtime:continue
        assert json.loads(meta.read_text())['views'][0]['sha256']==hashlib.sha256(shot.read_bytes()).hexdigest()
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(shot),'-vf','scale=1440:810:flags=lanczos','-frames:v','1','-update','1',str(dest)],check=True)
        print(kind,shot.stem)

