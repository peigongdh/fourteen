import subprocess,json,hashlib,sys
from pathlib import Path
root,temp=map(Path,sys.argv[1:3])
for shot in (x for x in sys.argv[3:] if x!="--keep"):
    setup=json.loads((root/'checks'/('motion-'+shot+'.json')).read_text())
    files=[temp/shot/('%04d.png'%i) for i in range(len(setup['views']))]
    assert all(hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'] for p,r in zip(files,setup['views']))
    path=root/'motion'/(shot+'.mp4')
    subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-framerate','24','-i',str(temp/shot/'%04d.png'),'-frames:v',str(len(files)),'-c:v','libx264','-preset','fast','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(path)],check=True)
    pr=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams'][0]
    hashes=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),'-f','framemd5','-']).decode().splitlines()
    frames=[a.split(',')[-1].strip() for a in hashes if not a.startswith('#')]
    assert len(frames)==len(files)==int(pr['nb_frames']) and pr['width']==setup['width'] and pr['avg_frame_rate']=='24/1'
    result=dict(frames=len(frames),width=pr['width'],height=pr['height'],unique=len(set(frames)),rate=24,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),decoded=frames)
    (root/'checks'/('video-'+shot+'.json')).write_text(json.dumps(result,indent=1))
    print(shot,result['frames'],result['unique'],'decoded',flush=True)
    assert len(set(frames))>=len(frames)-1
    if '--keep' not in sys.argv:
        # Only the numbered transient frames matching this exact capture record.
        print('reclaim',files[0],files[-1],sum(p.stat().st_size for p in files),flush=True)
        for p in files:p.unlink()
