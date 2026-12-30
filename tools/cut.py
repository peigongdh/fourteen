"""Edit the eight native Cycles shots into a legible, silent inspection reel."""
from pathlib import Path
import hashlib,json,sys,subprocess,tempfile
root=Path(sys.argv[1]).resolve()
raw=(root/'gallery/meters.js').read_text().split('=',1)[1].rstrip(';')
data=json.loads(raw)
shots=[
 ('Front',60,0,'十四圈','一辆纵置直四后驱轿车的机械剖面'),
 ('Chain',225,30,'一挡直行','一挡减速 3.5 倍，后桥再减速 4 倍'),
 ('Firing',64,0,'直列四缸','每转半圈，下一缸进入做功行程'),
 ('Shift',120,0,'从一挡到二挡','离合分开，拨叉回中，再接上二挡'),
 ('Split',72,0,'开放式差速器','左转时内轮少走，外轮多走'),
 ('Bend',171,0,'左转与停车','内外前轮指向同一个弯心'),
 ('Back',75,0,'倒车','输入轴正转，惰轮让输出方向反过来'),
 ('Ride',84,0,'悬架举升','隐藏近侧车轮，先抬前轮，再抬后轮'),
 ('Explode',128,0,'拆开与合拢','沿车辆中心线寻找每一段连接'),
 ('Rear',54,0,'十四圈　/　2.0 S','行驶与拆解均为运动学演示')
]
def reading(k,q):
    stats=[['气缸','直列四缸'],['排量','1,998 cc'],['变速箱','4 MT'],['驱动','后轮']]
    gear=['R','N','1','2','3','4'][int(q[3])+1]
    speed=['车速',f'{q[2]*.11309734:.1f} km/h']
    if k=='Chain':return [[label,f'{q[n]:.2f} 圈'] for label,n in zip(['曲轴','传动轴','左后轮','右后轮'],[9,10,11,12])]
    if k=='Firing':return [[str(j+1)+' 缸',['做功','排气','进气','压缩'][int(q[18+j])]] for j in range(4)]
    if k=='Shift':return [['挡位',gear],['分离行程',f'{round(q[4]*100)} %'],['发动机',f'{q[0]:.0f} rpm'],['输入轴',f'{q[1]:.0f} rpm']]
    if k=='Split':return [['左后轮',f'{q[5]:.1f} rpm'],['差速器壳',f'{q[2]:.1f} rpm'],['右后轮',f'{q[6]:.1f} rpm'],speed]
    if k=='Bend':return [speed,['左前轮',f'{q[7]:.1f}°'],['右前轮',f'{q[8]:.1f}°'],['车身转角',f'{q[15]:.1f}°']]
    if k=='Back':return [['挡位',gear],['发动机',f'{q[0]:.0f} rpm'],['传动轴',f'{q[2]*4:.0f} rpm'],speed]
    if k=='Ride':return [['前轮抬升',f'{q[13]:.0f} mm'],['后轮抬升',f'{q[14]:.0f} mm'],['轴距','2,640 mm'],['轮距','1,450 mm']]
    if k=='Explode':return [['分离行程',f'{q[17]*100:.0f} %'],['上车体','四门'],['传动轴','双万向节'],['后桥','整体桥']]
    return stats
def build(tmp,preview=False):
    frames=[];sources=[];filters=[];timeline={}
    for i,(k,n,hold,name,note) in enumerate(shots):
        single=k in ('Front','Rear')
        if single:
            src=['-framerate','24','-i',str(root/'stills'/(k+'.png'))]
            rows=[0]*n;pad=n-1
        else:
            src=['-i',str(root/'motion'/(k+'.mp4'))]
            a=root/'checks'/('motion-'+k+'.json')
            if preview and not a.exists():
                start=dict(Chain=0,Bend=368,Back=569,Ride=650,Explode=736)[k]
                rows=list(range(start,start+n))
            else:rows=[round(v['frame']) for v in json.loads(a.read_text())['views']]
            assert len(rows)==n
            pad=hold
        sources+=src
        filters.append(f'[{i}:v]scale=1440:810:flags=lanczos,setsar=1,format=yuv420p,fps=24,tpad=stop_mode=clone:stop={pad},trim=end_frame={n+hold},settb=1/24,setpts=N[v{i}]')
        timeline[k]=[len(frames),n,hold]
        for j,f in enumerate(rows+[rows[-1]]*hold):
            side='原创车型　 /　 1982' if single else f'{i:02d}　/　08　　 '+'运动学慢放' if k not in ['Explode','Ride'] else f'{i:02d}　/　08　　 结构演示'
            if k=='Chain' and j>=n:side='01　/　08　　 第 224 帧停格'
            frames.append(dict(section=side,name=name,note=note,time=min(j/(n-1),1),metrics=reading(k,data[f])))
    (tmp/'panels.json').write_text(json.dumps(frames,ensure_ascii=False))
    subprocess.run(['swift',str(Path(__file__).with_name('panel.swift')),str(tmp)],check=True)
    if preview:return
    dest=root/'Fourteen.mp4'
    filters+=[''.join('[v%d]'%i for i in range(len(shots)))+'concat=n=%d:v=1:a=0,settb=1/24,setpts=N[shots]'%len(shots),
              '[%d:v]settb=1/24,setpts=N[panel];[shots][panel]vstack=inputs=2:shortest=1,format=yuv420p,settb=1/24,setpts=N[complete]'%len(shots)]
    subprocess.run(['ffmpeg','-v','error','-nostdin','-y']+sources+['-framerate','24','-i',str(tmp/'%05d.png'),'-filter_complex',';'.join(filters),'-map','[complete]','-r','24','-c:v','libx264','-preset','fast','-crf','15','-movflags','+faststart',str(dest)],check=True)
    stats=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',dest]))['streams'][0]
    assert int(stats['nb_frames'])==len(frames) and stats['avg_frame_rate']=='24/1',stats
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(dest),'-f','null','-'],check=True)
    row=dict(frames=len(frames),rate=24,cuts=timeline,sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
    (root/'checks/reel.json').write_text(json.dumps(row,indent=1))
    print(row)
if __name__=='__main__':
    if len(sys.argv)>2:
        p=Path(sys.argv[2]);p.mkdir(exist_ok=True)
        build(p,True)
    else:
        with tempfile.TemporaryDirectory() as tmp:build(Path(tmp))
