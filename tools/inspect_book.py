"""Decode images and videos, reconcile saved kinematics, sampling evidence and viewer data."""
import base64,gzip,hashlib,json,statistics,subprocess,sys,struct
from pathlib import Path
from rebuild import photo,gray,motor,films
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pixels(p):
    raw=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-xerror','-i',p,'-vf','scale=112:63,format=gray','-f','rawvideo','-'])
    n=112*63
    assert len(raw)>0 and len(raw)%n==0
    chunks=[raw[i:i+n] for i in range(0,len(raw),n)]
    avg=[round(statistics.mean(x),2) for x in chunks]
    contrast=[round(statistics.pstdev(x),2) for x in chunks]
    assert min(avg)>10 and max(avg)<245 and min(contrast)>6,(p,min(avg),min(contrast))
    return dict(frames=len(chunks),brightness=[min(avg),max(avg)],min_contrast=min(contrast))
def audit(root):
    checks=root/'checks'
    def load(k):return json.loads((checks/(k+'.json')).read_text())
    results={}
    for k in ['complete','appended','power']:
        v=load(k);assert not v['failures'] and not v['external'] and v['frames']==865
        assert v['maxima']['wheel_path_mm']<.025 and v['minima']['valve_piston_axial_mm']>6
    assert load('complete')['samples']==load('appended')['samples']==load('power')['samples']
    assert load('instruments')['frames']==865
    assert sum(t['samples'] for t in load('ratios').values())==480
    assert len(load('clearance'))==6 and not any(q['pairs'] for q in load('clearance'))
    assert len(load('teeth'))==11 and not any(q['hits'] for q in load('teeth'))
    for label,sub,keys in [('stills','proof',photo+motor),('clay','shade',gray+motor[:-1])]:
        for name in keys:
            view=load(label+'-'+name)['views'][0]
            if label=='clay':
                for item in ['frame','projection','lens' if view['projection']=='PERSP' else 'ortho','position','rotation','shift']:
                    assert view[item]==load('stills-'+name)['views'][0][item],(item,name)
            for folder,sz in [(label,(3840,2160)),(sub,(1440,810))]:
                p=root/folder/(name+'.png')
                with p.open('rb') as f:header=f.read(24)
                assert header[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',header[16:24])==sz,p
                if folder==label:assert view['sha256']==sha(p),p
                results[str(p.relative_to(root))]=pixels(p)
    for name,(size,samples,n) in films.items():
        cfg=load('motion-'+name)
        assert cfg['width']==size and cfg['samples']==samples and len(cfg['views'])==n
        p=root/'motion'/(name+'.mp4')
        stats=load('video-'+name)
        assert stats['sha256']==sha(p) and len(stats['decoded'])==stats['frames']==n
        assert stats['width']==size and stats['height']==size*9//16
        u=pixels(p);assert u['frames']==n,(p,u)
        results[str(p.relative_to(root))]=u
    book=load('reel');movie=root/'Fourteen.mp4'
    assert sha(movie)==book['sha256']
    stats=pixels(movie)
    assert stats['frames']==book['frames']==1083
    results[movie.name]=stats
    meta=load('explorer')
    data=(root/'gallery/model.js').read_text().split('window.zipped="')[1].split('"')[0]
    decoded=gzip.decompress(base64.b64decode(data))
    assert len(decoded)==meta['bytes'] and hashlib.sha256(decoded).hexdigest()==meta['sha256']
    assert meta['frames']==865 and len(meta['nodes'])>100
    meter=json.loads((root/'gallery/meters.js').read_text().split('=',1)[-1].rstrip(';'))
    assert len(meter)==865 and meter[224][9:13]==[14,4,1,1]
    assert abs(meter[440][5]+meter[440][6]-300)<1.e-4
    for name in ['Fourteen','Vehicle','Road','Drive','GearLab']:assert (root/'world'/(name+'.blend')).stat().st_size>1000000
    (checks/'media.json').write_text(json.dumps(results,indent=1))
    print('PASS',len(results),'media',sum(r['frames'] for r in results.values()),'images / video frames decoded')
if __name__=='__main__':audit(Path(sys.argv[1]))
