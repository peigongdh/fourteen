"""Tooth body sampling. Use the base tooth surfaces before edge radii."""
import bpy as b,sys,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
sc=b.context.scene
pairs=[]
spur=sorted([o for o in sc.objects if o.name.startswith('Spur gear')],key=lambda o:o.name)
cones={o.parent.name:o for o in sc.objects if o.name.startswith('Straight bevel teeth')}
for i in [0,2,4,6,8,9]:pairs.append((spur[i],spur[i+1]))
pairs.append((cones['Pinion'],cones['Carrier']))
for s in ['Spider-1','Spider1']:
    for d in ['Half l','Half r']:pairs.append((cones[s],cones[d]))
def tree(o):
    me=o.data;m=o.matrix_world
    return BVHTree.FromPolygons([m@v.co for v in me.vertices],[p.vertices[:] for p in me.loop_triangles],all_triangles=True)
records=[]
for n,(a,d) in enumerate(pairs):
    samples=[t/48 for t in range(49)] if n<7 else [438+t/3 for t in range(42)]
    if n==6:samples=[t/4 for t in range(84)]
    overlap=[]
    for f in samples:
        sc.frame_set(int(f),subframe=f-int(f))
        overlap.append(len(tree(a).overlap(tree(d))))
    data=dict(a=a.parent.name,b=d.parent.name,n=len(samples),start=samples[0],end=samples[-1],peak=max(overlap),hits=sum(int(x>0) for x in overlap))
    print(data,flush=True)
    records.append(data)
Path(sys.argv[-1]).write_text(json.dumps(records,indent=2))
assert all(not r["hits"] for r in records)
