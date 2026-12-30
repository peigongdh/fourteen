import bpy as b, math,json,sys
from pathlib import Path
s=b.context.scene
parts=b.data.objects
reports={}
for i,(g,ratio) in enumerate(zip(['1','2','3','4','N','R'],[3.5,2.1,35/24,1,0,-3.5])):
    errors=[]
    for j in range(80):
        s.frame_set(i*80+j)
        a=parts['Crank'].rotation_euler.x;h=parts['Output'].rotation_euler.x
        A=parts['sleeve12'].location.x*1000-720.5;B=parts['sleeve34'].location.x*1000-563.5;R=870-parts['Reverse sleeve'].location.x*1000
        assert abs(A-{0:13,1:-13}.get(i,0))<.01 and abs(B-{2:13,3:-13}.get(i,0))<.01 and abs(R-(12 if i==5 else 0))<.01
        errors.append(abs(h-(a/ratio if ratio else 0)))
        for d in ['l','r']:errors.append(abs(h-4*parts['Hub r'+d].rotation_euler.y))
    assert max(errors)<5e-6
    reports[g]=dict(samples=80,ratio=ratio,maxErrorRad=max(errors))
Path(sys.argv[-1]).write_text(json.dumps(reports,indent=2))
print(reports)
