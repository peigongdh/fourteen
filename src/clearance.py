"""Intersections between specified surface pairs after modifiers. No all-pairs or swept-volume claim."""
import bpy as b,sys,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
s=b.context.scene
root=b.data.collections['14 / Touring • complete vehicle']
def select(prefix,start=''):
    return [o for c in root.children if c.name.startswith(prefix) for o in c.objects if o.type in ('MESH','CURVE') and o.name.startswith(start)]
def tree(parts):
    dg=b.context.evaluated_depsgraph_get()
    vs=[];fs=[];names=[]
    for o in parts:
        app=o.evaluated_get(dg)
        me=app.to_mesh()
        n=len(vs)
        mat=app.matrix_world
        vs.extend(mat@v.co for v in me.vertices)
        fs.extend(tuple(n+j for j in p.vertices) for p in me.loop_triangles)
        names.extend([o.name]*len(me.loop_triangles))
        app.to_mesh_clear()
    assert vs and fs
    return BVHTree.FromPolygons(vs,fs,all_triangles=True),names
results=[]
def test(f,label,u,v):
    a,n=tree(u);b,m=tree(v)
    hits=a.overlap(b)
    pairs=sorted(set((n[i],m[j]) for i,j in hits))
    results.append(dict(frame=f,test=label,triangles=[len(n),len(m)],intersections=len(hits),pairs=pairs))
    print(f,label,len(hits),pairs[:8],flush=True)
s.frame_set(0)
test(0,'bonnet vs induction, cooling and cam cover',select('62'),select(('12','54','55','56','57')))
for f in [0,417,450,672,707]:
    s.frame_set(f)
    axles='fr' if f==0 else 'r' if f==707 else 'f'
    tyres=[o for a in axles for o in select('45 • Tyre '+a,('400 tread','185 /'))]
    test(f,'tyres vs fender skin, rolled lips and wheel tubs',tyres,select('61',('Rolled wheel','Welded skin'))+select('52','Inner wheel tub'))
Path(sys.argv[-1]).write_text(json.dumps(results,indent=2))
assert not any(r['pairs'] for r in results)

