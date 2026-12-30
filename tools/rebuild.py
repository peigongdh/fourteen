"""Local rebuild. Every production run starts in a new directory, including scratch space."""
import os,sys,subprocess,json,shutil,tempfile,hashlib,argparse
from pathlib import Path
here=Path(__file__).resolve().parents[1]
b=os.environ.get("BLENDER") or shutil.which('blender') or '/Applications/Blender.app/Contents/MacOS/Blender'
base=[b,'-b','--factory-startup','--disable-autoexec','--python-exit-code','1']

if __package__:
    from . import manifest, release
else:
    import manifest, release

motor, photo, gray, films = manifest.MOTOR, manifest.PHOTO, manifest.GRAY, manifest.FILMS

def assets(root, work):
    world = root / 'world'
    record = root / 'checks'
    run(sys.executable, '-B', '-m', 'unittest', 'discover', '-s', 'tests')
    blend('build', world, 'car')
    blend('verify', record / 'complete.json', scene=world / 'Fourteen.blend')
    run(*base, world / 'Vehicle.blend', '-P', here / 'tools/check_vehicle.py',
        '--', record / 'vehicle.json')
    blend('append_test', world / 'Vehicle.blend', work / 'Append.blend')
    blend('verify', record / 'appended.json', scene=work / 'Append.blend')
    shoot(root, work, 'Fourteen', *(f'stills:{key}:3840:16' for key in release.SHOTS))

def run(*cmd):
    subprocess.run(cmd,cwd=here,check=True,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'))
def blend(program,*args,scene=None):
    run(*base,*([scene] if scene else []),'-P',here/'src'/(program+'.py'),'--',*args)
def masters(root,work,all_checks=True):
    out=root/'world'
    record=root/'checks'
    run(sys.executable,'-B','-m','unittest','discover','-s','tests')
    for name,test,key,mode in [('Drive','verify','power','drive'),('GearLab','dynotest','ratios','bench'),('Fourteen','verify','complete','car')]:
        blend('build',out,mode)
        blend(test,record/(key+'.json'),scene=out/(name+'.blend'))
    if all_checks:
        for scene,key in [('Fourteen','studio'),('Drive','drive'),('Road','road')]:
            blend('framing',record/('framing-'+key+'.json'),scene=out/(scene+'.blend'))
        for name in ['instruments','teeth','clearance']:blend(name,record/(name+'.json'),scene=out/'Fourteen.blend')
        blend('append_test',out/'Vehicle.blend',work/'Append.blend')
        blend('verify',record/'appended.json',scene=work/'Append.blend')
def shoot(root,work,scene,*jobs):
    blend('capture',root,work,*jobs,scene=root/'world'/(scene+'.blend'))
def book(root,work):
    for name,keys,clay,color_n,clay_n in [('Drive',motor,motor[:-1],16,6),('Fourteen',photo,gray,12,5)]:
        shoot(root,work,name,*['stills:%s:3840:%d'%(k,color_n) for k in keys],*['clay:%s:3840:%d'%(k,7 if k=='Interior' else clay_n) for k in clay])
    run(sys.executable,'tools/previews.py',root)
    blend('explorer',root,scene=root/'world/Fourteen.blend')
    manifest.copy_gallery(root)
    (root/'motion').mkdir(exist_ok=True)
    for k,(size,samples,n) in films.items():
        origin='Drive' if k in ['Chain','Firing','Shift','Split'] else 'Fourteen'
        shoot(root,work,origin,f'motion:{k}:{size}:{samples}')
        run(sys.executable,'src/encode.py',root,work,k)
    run(sys.executable,'tools/cut.py',root)
    shutil.copyfile(here/'docs/offline.md',root/'README.md')
    run(sys.executable,'tools/inspect_book.py',root)
    run(sys.executable,'tools/timeline.py',root)
def compare(root,reference,work):
    summary={}
    # Re-render two independently saved copies using identical, small inspection cameras.
    for sub,keys in [('Fourteen',['Front','Parts']),('Drive',['Engine','Gear'])]:
        for label,src in [('reference',reference),('rebuilt',root)]:
            folder=work/label
            (folder/'checks').mkdir(parents=True,exist_ok=True)
            blend('capture',folder,work,*['probe:%s:800:4'%k for k in keys],scene=src/'world'/(sub+'.blend'))
        for k in keys:
            images=[]
            for label in ['reference','rebuilt']:
                p=work/label/'probe'/(k+'.png')
                images.append(subprocess.check_output(['ffmpeg','-v','error','-i',p,'-pix_fmt','rgb24','-f','rawvideo','-']))
            old,new=images
            assert len(old)==len(new)==800*450*3
            diff=[abs(a-b) for a,b in zip(old,new)]
            summary[k]=dict(width=800,height=450,channels=len(diff),maximum=max(diff),mean=sum(diff)/len(diff),
                            before=hashlib.sha256(old).hexdigest(),after=hashlib.sha256(new).hexdigest())
            assert old==new,summary[k]
    a=json.loads((reference/'checks/complete.json').read_text())
    b=json.loads((root/'checks/complete.json').read_text())
    assert a==b
    (root/'checks/rebuild.json').write_text(json.dumps(summary,indent=2))
    print(summary)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('destination',type=Path)
    group=ap.add_mutually_exclusive_group()
    group.add_argument('--assets',action='store_true',help='build the vehicle library and three 4K renders, check and package them')
    group.add_argument('--all',action='store_true',help='also shoot the full album, movies, offline viewer and Swift reel')
    group.add_argument('--compare',type=Path,help='check a second build against an existing portable book')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Validation requires Python without optimization')
    if args.all:
        manifest.check_tree(here, manifest.SOURCE, source=True)
        if sys.platform != 'darwin' or not all(shutil.which(cmd) for cmd in ('swift','ffmpeg','ffprobe')):
            ap.error('--all needs macOS, Swift with AppKit, ffmpeg and ffprobe')
    if args.assets:
        from compression import zstd  # Fail before building if the system Python lacks zstd.
    if not shutil.which(b):
        ap.error('Set BLENDER to the Blender executable')
    d = args.destination.resolve()
    if d.is_relative_to(here):
        ap.error('Choose a destination outside the source tree')
    d.mkdir(parents=True, exist_ok=False)
    (d / 'checks').mkdir()
    with tempfile.TemporaryDirectory(dir=d) as temp:
        work = Path(temp)
        if args.assets:
            assets(d, work)
        else:
            masters(d, work, not args.compare)
            if args.all:
                book(d, work)
            if args.compare:
                compare(d, args.compare.resolve(), work)
    # Seal only after the temporary scene and the rendering scratch files are gone.
    if args.all:
        manifest.snapshot(d)
    if args.assets:
        release.package(d, d / (release.BUNDLE + '.zip'))
