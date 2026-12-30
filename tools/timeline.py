"""Match each edited frame above the instrument panel to its independent source."""
import sys,json,subprocess
from pathlib import Path
def planes(path,whole=False):
    vf=('crop=1440:810:0:0,' if whole else '')+'scale=128:72:flags=area,format=gray'
    buf=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-xerror','-i',path,'-vf',vf,'-f','rawvideo','-'])
    size=128*72
    assert len(buf)%size==0
    return [buf[i:i+size] for i in range(0,len(buf),size)]
def check(root):
    schedule=json.loads((root/'checks/reel.json').read_text())
    film=planes(root/'Fourteen.mp4',True)
    assert len(film)==schedule['frames']
    results={};total=0
    for key,(start,count,hold) in schedule['cuts'].items():
        if key in ('Front','Rear'):strip=planes(root/'stills'/(key+'.png'))*count
        else:strip=planes(root/'motion'/(key+'.mp4'))
        assert start==total and len(strip)==count
        frames=strip+strip[-1:]*hold
        errors=[sum(abs(a-b) for a,b in zip(src,film[start+i]))/len(src) for i,src in enumerate(frames)]
        results[key]=dict(frame=start,n=len(frames),max_average_error_8bit=max(errors),mean=sum(errors)/len(errors))
        assert max(errors)<3.5,(key,max(errors))
        total+=len(frames)
    assert total==len(film)
    print('Timeline matched',total,max(s['max_average_error_8bit'] for s in results.values()))
    (root/'checks/timeline.json').write_text(json.dumps(results,indent=2))
if __name__=='__main__':check(Path(sys.argv[1]))
