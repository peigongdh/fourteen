"""Compact offline display mesh, plus per-frame Blender transforms relative to the vehicle.
Compatible with Blender 5.2 bundled numpy. Nothing is written into the Blender file."""
import bpy as b, sys, numpy as np, json, gzip, base64, hashlib
from pathlib import Path
from collections import defaultdict
sys.path.insert(0,str(Path(__file__).parent))
from drive import solve,cylinder
out=Path(sys.argv[-1])
for name in ['checks','gallery']:(out/name).mkdir(exist_ok=True,parents=True)
scene=b.context.scene
vehicle=b.data.collections['14 / Touring • complete vehicle']
ref=b.data.objects['Front axle datum']
scene.frame_set(0)
dg=b.context.evaluated_depsgraph_get()
pivots=[ref]
blocks=defaultdict(list)
scout=[]
def transform(q,M):
    m=np.asarray(M)
    return q@m[:3,:3].T+m[:3,3]
for c in vehicle.children:
    key=int(c.name[:2])
    for obj in c.objects:
        if obj.type not in ('MESH','CURVE','FONT') or obj.hide_render:continue
        parent=obj
        while parent!=ref and not parent.animation_data and parent.parent:parent=parent.parent
        if parent not in pivots:pivots.append(parent)
        ev=obj.evaluated_get(dg)
        # Full skin, glass, text and sweeps. Skip tiny bevels on mechanical fasteners.
        evaluated=obj.type!='MESH' or any(m.type in ['SOLIDIFY','SUBSURF'] for m in obj.modifiers)
        mesh=ev.to_mesh() if evaluated else obj.data
        if not len(mesh.loop_triangles) or not mesh.materials:continue
        m=mesh.materials[0]
        glass=m.name=='Solar windscreen'
        col=np.clip(m.diffuse_color[:3],0,1)
        if glass:col=np.array([.21,.39,.45])
        pos=np.empty(len(mesh.vertices)*3,'f')
        mesh.vertices.foreach_get('co',pos)
        pos=pos.reshape(-1,3)
        arr=np.empty(len(mesh.loop_triangles)*3,'i')
        mesh.loop_triangles.foreach_get('vertices',arr)
        tri=arr.reshape(-1,3)
        if evaluated:ev.to_mesh_clear()
        if key in (45,52,60,61,62,63,64,65,66,67,70,71,72) and max(obj.dimensions)>.058:
            world=transform(pos,ev.matrix_world)
            scout.append((world,tri,col))
        local=transform(pos,parent.matrix_world.inverted_safe()@ev.matrix_world)
        rgba=np.rint(np.append(np.sqrt(col),.29 if glass else 1)*255).astype('u1')
        blocks[(glass,key,pivots.index(parent))].append((local,tri,rgba))
def compact(step):
    pieces=[]
    for v,t,c in scout:
        if len(v)>18:
            ids=((v-v.min(axis=0))/step).astype(np.int64)@np.array([1,10000,100000000])
            _,idx,num=np.unique(ids,return_inverse=True,return_counts=True)
            v=np.column_stack([np.bincount(idx.ravel(),weights=x)/num for x in v.T])
            t=idx.ravel()[t]
            t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
        if len(t):pieces.append(np.concatenate([v[t],np.broadcast_to(c,(len(t),1,3))],axis=1))
    return np.concatenate(pieces,axis=0)
step=.013
for _ in range(15):
    t=compact(step)
    if len(t)<94000:break
    step*=max((len(t)/94000)**.5,1.14)
payload=json.dumps(dict(positions=np.round(t[:,:3].ravel(),4).tolist(),colors=np.round(t[:,3,:],3).repeat(3,axis=0).ravel().tolist()),separators=(',',':'),allow_nan=False)
assert len(payload)<(16<<20)
(out/'checks/scout.json').write_text(payload)
print('Scout',len(t),len(payload),flush=True)
vertices=[];indices=[];n=j=0;groups=[]
for (glass,key,pivot),items in sorted(blocks.items()):
    first=j
    for xyz,tr,col in items:
        data=np.empty((len(xyz),16),'u1')
        data[:,:12]=xyz.astype('<f4').view('u1').reshape(-1,12)
        data[:,12:]=col
        vertices.append(data)
        indices.append((tr+n).astype('<u4'))
        j+=tr.size;n+=len(xyz)
    groups.append([key,pivot,first,j-first,int(glass)])
meta=dict(groups=groups,vertices=n,indices=j,frames=865,nodes=[o.name for o in pivots])
print('Extracting',n,j,len(groups),len(pivots),flush=True)
mats=[];meters=[]
for i,q in enumerate(solve()):
    scene.frame_set(i)
    inverse=ref.matrix_world.inverted_safe()
    mats.append([np.asarray(inverse@o.matrix_world).T for o in pivots])
    phases=[int(cylinder(q['crank'],k)[-1]/np.pi)%4 for k in range(4)]
    meters.append([round(x,4) for x in [q['rpm'],q['inp'],q['wheel'],q['gear'],q['clutch'],q['wheel']*(1-q['k']*725),q['wheel']*(1+q['k']*725),q['steerl']*180/np.pi,q['steerr']*180/np.pi,q['crank']/(2*np.pi),q['main']/(2*np.pi),q['rl']/(2*np.pi),q['rr']/(2*np.pi),q['frontlift'],q['rearlift'],q['yaw']*180/np.pi,q['travel']/1000,q['explode'],*phases]])
mats=np.asarray(mats,dtype='<f4')
assert np.isfinite(mats).all()
raw=np.concatenate(vertices).tobytes()+np.concatenate(indices).tobytes()+mats.tobytes()
pack=base64.b64encode(gzip.compress(raw,compresslevel=6,mtime=0)).decode()
(out/'gallery/model.js').write_text('window.assembly='+json.dumps(meta,ensure_ascii=False)+';window.zipped="'+pack+'";')
(out/'gallery/meters.js').write_text('window.readings='+json.dumps(meters,separators=(',',':'))+';')
meta.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),scout_triangles=len(t))
(out/'checks/explorer.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1))
print('Complete',len(raw),len(pack))

