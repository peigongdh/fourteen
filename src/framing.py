"""Vehicle-only projected bounds of render-visible object boxes in the default cameras."""
import bpy as b,numpy as np
s=b.context.scene
car=b.data.collections['14 / Touring • complete vehicle']
samples=[]
for f in ([0,222,438,610,*range(736,865,4)] if s.frame_start==0 else [368,410,435,490,551,627,644]):
    s.frame_set(f)
    cam=s.camera
    dg=b.context.evaluated_depsgraph_get()
    q=np.array(cam.calc_matrix_camera(dg,x=1920,y=(1080 if s.render.resolution_y==2160 else 960))@cam.matrix_world.inverted())
    lo=np.array([1.,1.]);hi=-lo
    for c in car.children:
        if c.hide_render:continue
        for o in c.objects:
            if o.type not in ('MESH','CURVE','FONT') or o.hide_render:continue
            mat=q@np.array(o.matrix_world)
            pts=np.array(o.bound_box)@mat[:,:3].T+mat[:,3]
            pts=pts[:,:2]/pts[:,3,None]
            lo=np.minimum(lo,pts.min(axis=0));hi=np.maximum(hi,pts.max(axis=0))
    samples.append([f,*lo.tolist(),*hi.tolist()])
    print('TEST',cam.name,cam.parent and cam.parent.name,f,np.round(lo,2),np.round(hi,2),flush=True)

import json,sys
assert all(max(abs(x) for x in r[1:])<.99 for r in samples)
from pathlib import Path
Path(sys.argv[-1]).write_text(json.dumps(dict(camera=cam.name,limit=0.99,columns=['frame','minX','minY','maxX','maxY'],bounds=samples),indent=2))
