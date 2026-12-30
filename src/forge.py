"""FOURTEEN / 01.  Kinematic exhibit.  Blender 5.2, lengths below in mm."""
import bpy as b, math, sys, os
from math import pi, sin, cos, atan, asin, sqrt, radians
from mathutils import Vector
from pathlib import Path
out=Path(__file__).resolve().parent
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.unit_settings.system='METRIC'
s.render.engine='CYCLES'
s.render.resolution_percentage=100
s.render.resolution_x=2400
s.render.resolution_y=1200
s.render.fps=24
s.frame_start=0
s.frame_end=len(rows)-1
s.view_settings.exposure=-.39
s.cycles.samples=12
s.cycles.max_bounces=5
s.cycles.use_denoising=True
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.world=b.data.worlds.new("North light")
s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.33,.38,.47,1)
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.43
b.context.preferences.filepaths.save_version=0
def metal():
    try:
        c=b.context.preferences.addons['cycles'].preferences
        c.compute_device_type='METAL'
        c.refresh_devices()
        if any(d.type=='METAL' for d in c.devices):
            for d in c.devices: d.use=d.type=='METAL'
            s.cycles.device='GPU'
    except Exception: pass
metal()
def mat(name,col,met=.8,rough=.26,noise=False):
    m=b.data.materials.new(name)
    m.diffuse_color=(*col,1)
    m.use_nodes=True
    nd=m.node_tree.nodes
    bs=nd.get('Principled BSDF')
    bs.inputs[0].default_value=(*col,1)
    bs.inputs['Metallic'].default_value=met
    bs.inputs['Roughness'].default_value=rough
    if noise:
        n=nd.new("ShaderNodeTexNoise")
        n.inputs['Scale'].default_value=1450
        n.inputs['Detail'].default_value=2
        tex=nd.new("ShaderNodeTexCoord")
        bump=nd.new("ShaderNodeBump")
        bump.inputs['Strength'].default_value=.23
        bump.inputs['Distance'].default_value=.000055
        L=m.node_tree.links
        L.new(tex.outputs['Object'],n.inputs['Vector'])
        L.new(n.outputs['Fac'],bump.inputs['Height'])
        L.new(bump.outputs[0],bs.inputs['Normal'])
    return m
al=mat('Turned aluminium',(.57,.62,.66),.84,.27,1)
ss=mat('Polished steel',(.7,.73,.77),.94,.17)
fe=mat('Gunmetal',(.105,.14,.175),.86,.27,1)
bk=mat('Black oxide',(.033,.043,.055),.76,.29)
br=mat('Phosphor bronze',(.73,.33,.068),.83,.25,1)
bl=mat('Midnight teal enamel',(.012,.086,.109),.48,.26,1)
red=mat('Signal vermilion',(.88,.063,.016),.32,.24)
yw=mat('Apricot enamel',(.98,.42,.033),.33,.21)
rub=mat('Vulcanised rubber',(.017,.021,.026),.07,.49,1)
iv=mat('Ivory',(.92,.86,.65),.15,.31)
floor=mat('Slate',(.031,.042,.058),.12,.45)
parent=None
def group(t,root=None,container=None):
    global parent
    parent=root
    global col
    col=b.data.collections.new(t)
    (container or library).children.link(col)
    return col
def obj(name,data,pos,par=None,rot=(0,0,0)):
    o=b.data.objects.new(name,data)
    col.objects.link(o)
    if par or parent:o.parent=par or parent
    o.location=Vector(pos)*.001
    o.rotation_euler=rot
    if data is None:o.empty_display_size=.012
    return o
def mesh(name,vs,fs,m,pos=(0,0,0),p=None,rot=(0,0,0),bev=0,smooth=False):
    me=b.data.meshes.new(name)
    me.from_pydata([tuple(t*.001 for t in v) for v in vs],[],fs)
    me.materials.append(m)
    me.update()
    if smooth:
        for f in me.polygons: f.use_smooth=True
        me.set_sharp_from_angle(angle=radians(35))
    o=obj(name,me,pos,p,rot)
    if bev:
        mod=o.modifiers.new('Edge breaks','BEVEL')
        mod.width=bev*.001
        mod.segments=3 if bev>1 else 2
        mod.limit_method='ANGLE'
        mod.angle_limit=radians(32)
        mod.harden_normals=True
        mod.use_clamp_overlap=True
    return o
def box(pos,size,m,p=None,bv=1,rot=(0,0,0),name='Block'):
    x,y,z=(a/2 for a in size)
    return mesh(name,[(i*x,j*y,k*z) for k in [-1,1] for j in [-1,1] for i in [-1,1]],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],m,pos,p,rot,bv)
def pt(axis,h,r,a):
    t=(h,r*cos(a),r*sin(a))
    return t[-axis:]+t[:-axis] if axis else t
def turn(pos,profile,m,p=None,ax=0,bv=.4,n=80,name='Journal',arc=None):
    vs=[];fs=[]
    a0,a1=arc or (0,2*pi)
    k=n+int(bool(arc))
    for h,r in profile:
        for j in range(k):vs.append(pt(ax,h,max(.01,r),a0+(a1-a0)*j/n))
    for i in range(len(profile)):
        for j in range(n):
            l=i*k;u=((i+1)%len(profile))*k;t=(j+1)%k
            fs.append((l+j,l+t,u+t,u+j))
    if arc:
        fs.extend([tuple(i*k for i in range(len(profile))),tuple(i*k+n for i in reversed(range(len(profile))))])
    return mesh(name,vs,fs,m,pos,p,bev=bv,smooth=True)
def cy(pos,r,w,m,p=None,ax=0,ri=0,bv=.4,n=72,name='Bearing'):
    return turn(pos,[(-w/2,r),(w/2,r),(w/2,ri),(-w/2,ri)],m,p,ax,bv,n,name)
def circ(pos,axis,r,a,h=0):
    return tuple(i+j for i,j in zip(pos,pt(axis,h,r,a)))
def bolt(pos,p=None,ax=0,r=5,m=ss,sign=1):
    cy(pos,r*1.2,r*.23,bk,p,ax,r*.5,.18,28)
    cy(circ(pos,ax,0,0,sign*r*.4),r,r*.8,m,p,ax,r*.43,.21,6,'Socket')
    cy(circ(pos,ax,0,0,sign*r*.31),r*.57,r*.22,bk,p,ax,0,.05,12)
def bolts(pos,p,axis,r,n,rad=4,sgn=1,phi=0,m=ss):
    for i in range(n):bolt(circ(pos,axis,r,i*2*pi/n+phi),p,axis,rad,m,sgn)
def label(txt,pos,size,m,rot=(0,0,0),p=None):
    f=b.data.curves.new('Engraving','FONT')
    f.body=txt;f.align_x='CENTER';f.align_y='CENTER';f.size=size/1000
    f.extrude=.00009;f.materials.append(m)
    return obj(txt,f,pos,p,rot)
def gear(pos,z,module,w,m,p,phase=0,name='Spur gear'):
    # symmetric involute flanks, 20 degrees, with backlash
    R=z*module/2;root=R-1.23*module;tip=R+.94*module;rb=R*cos(radians(20))
    def da(r):
        t=sqrt(max(0,(r/rb)**2-1))
        return .47*pi/z+math.tan(radians(20))-radians(20)-t+atan(t)
    fl=[(root,-.78*pi/z),(root,-da(root)-.08*pi/z)]
    fl+=[(r,-da(r)) for r in [max(rb,root+.08*module)+(tip-max(rb,root+.08*module))*i/6 for i in range(7)]]
    profile=fl+[(r,-a) for r,a in reversed(fl)]
    rim=[(r,phase+2*pi*i/z+a) for i in range(z) for r,a in profile]
    k=len(rim);vs=[];fs=[]
    for h,r0 in [(-w/2,None),(w/2,None),(w/2,root-4),(-w/2,root-4)]:
        vs.extend([pt(0,h,r0 or r,a) for r,a in rim])
    for j in range(4):
        for i in range(k):
            t=(i+1)%k;l=j*k;u=((j+1)%4)*k
            fs.append((l+i,l+t,u+t,u+i))
    mesh(name,vs,fs,m,pos,p,bev=.14,smooth=True)
    cy(pos,root-3.8,w*.65,m,p,0,12,.65)
    cy(pos,18,w+4,m,p,0,12,.65)
    for d in [-1,1]:
        cy(circ(pos,0,0,0,d*(w*.35)),root-5.7,1.1,ss,p,0,root-7,.2)
        if root>31:
            for i in range(8):
                q=circ(pos,0,(root+11)*.5,i*pi/4,d*w*.327)
                cy(q,(root-24)*.31,.6,bk,p,0,0,.16,24)
    box(circ(pos,0,root-2.3,phase),(w+.3,3.4,3.2),yw if m!=br else red,p,.28,(phase,0,0),'Gear index')
def bevelgear(o,axis,sign,rad,h,z,scale,m,ph=0,depth=3.6):
    # simplified straight bevel teeth, common apex
    length=sqrt(rad*rad+h*h)
    def point(k,a,v):
        return pt(axis,sign*(k*h-v*rad/length),k*rad+v*h/length,a+ph)
    vs=[];fs=[]
    for i in range(z):
        j=len(vs)
        for k in [scale,1]:
            for d,w in ((-1.05,.33),(.86,.145)):
                for f in [-1,1]:vs.append(point(k,2*pi*(i+f*w)/z,k*depth*d))
        for face in [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)]:
            fs.append(tuple(j+c for c in (face if sign>0 else reversed(face))))
    mesh('Straight bevel teeth',vs,fs,m,p=o,bev=.42)
    inside=rad*scale-6
    outline=[(sign*(scale*h+.99*depth*scale*rad/length),scale*(rad-.99*depth*h/length)),(sign*(h+.99*depth*rad/length),rad-.99*depth*h/length),(sign*(h+depth*rad/length+6),rad-1.35*depth*h/length),(sign*(h+depth*rad/length+6),inside),(sign*(scale*h+depth*rad/length),inside)]
    turn((0,0,0),outline if sign>0 else outline[::-1],m,o,axis,.52,96,'Bevel rim')


def point(o,target):
    o.rotation_euler=(Vector(target)*.001-o.location).to_track_quat('-Z','Y').to_euler()
def cam(name,pos,target,width):
    data=b.data.cameras.new(name)
    o=obj(name,data,pos)
    data.type='ORTHO';data.ortho_scale=width/1000;data.clip_start=.01;data.clip_end=100
    point(o,target)
    return o
def light(name,pos,target,size,power,color):
    d=b.data.lights.new(name,'AREA')
    d.energy=power;d.color=color;d.shape='RECTANGLE'
    d.size=size[0]/1000;d.size_y=size[1]/1000
    o=obj(name,d,pos);point(o,target)

def animate(o,path,index,fn):
    arr=[fn(q) for q in rows]
    if not o.animation_data:o.animation_data_create()
    if not o.animation_data.action:o.animation_data.action=b.data.actions.new(o.name+' / baked')
    a=o.animation_data.action
    curve=a.fcurve_ensure_for_datablock(o,path,index=index)
    pairs=[(j,v) for j,v in enumerate(arr) if j in (0,len(arr)-1) or abs(2*v-arr[j-1]-arr[j+1])>1e-10]
    curve.keyframe_points.add(count=len(pairs))
    curve.keyframe_points.foreach_set('co',[v for pair in pairs for v in pair])
    for key in curve.keyframe_points:key.interpolation='LINEAR'
    curve.update()
    return o
def rot(o,axis,fn):return animate(o,'rotation_euler',axis,fn)
def move(o,axis,fn):return animate(o,'location',axis,lambda q:fn(q)*.001)
def pivot(name,pos=(0,0,0),p=None):return obj(name,None,pos,p)
def axis(name,base,ax,fn,p=None):return rot(pivot(name,base,p),ax,fn)
def pipe(pts,r,m,p=None,name='Hose',closed=False,smooth=True):
    c=b.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r/1000;c.bevel_resolution=3;c.resolution_u=4;c.use_fill_caps=True
    a=c.splines.new('BEZIER' if smooth else 'POLY')
    if smooth:
        a.bezier_points.add(len(pts)-1)
        for h,t in zip(a.bezier_points,pts):
            h.co=Vector(t)*.001;h.handle_left_type=h.handle_right_type='AUTO'
    else:
        a.points.add(len(pts)-1)
        for h,t in zip(a.points,pts):h.co=(*(v*.001 for v in t),1)
    a.use_cyclic_u=closed;c.materials.append(m)
    return obj(name,c,(0,0,0),p)
def link(a,d,r,m,p=None,n=32,name='Link'):
    delta=Vector(d)-Vector(a);o=cy((Vector(a)+Vector(d))*.5,r,delta.length,m,p,2,0,min(r*.15,1.3),n,name)
    o.rotation_euler=delta.to_track_quat('Z','Y').to_euler()
    return o
def sheet(name,vs,m,depth=1,p=None,bev=0,reverse=False):
    idx=list(range(len(vs)))
    o=mesh(name,vs,[idx[::-1] if reverse else idx],m,p=p)
    if depth:
        mod=o.modifiers.new('Gauge','SOLIDIFY');mod.thickness=depth*.001;mod.offset=0
    if bev:
        mod=o.modifiers.new('Radius','BEVEL');mod.width=bev*.001;mod.segments=3
    return o
def surface(name,grid,m,p=None,thick=0,sub=0,cyclic=False,flip=False,bv=0):
    vs=[v for row in grid for v in row];n=len(grid[0]);fs=[]
    for i in range(len(grid)-1):
        for j in range(n if cyclic else n-1):
            a=i*n+j;c=i*n+(j+1)%n;face=(a,a+n,c+n,c);fs.append(face[::-1] if flip else face)
    o=mesh(name,vs,fs,m,p=p)
    for poly in o.data.polygons:poly.use_smooth=True
    if sub:
        mod=o.modifiers.new('Form','SUBSURF');mod.levels=mod.render_levels=sub
    if thick:
        mod=o.modifiers.new('Shell','SOLIDIFY');mod.thickness=thick*.001;mod.offset=0
    if bv:
        mod=o.modifiers.new('Radius','BEVEL');mod.width=bv*.001;mod.segments=3
    return o
def spring(pos,r,w,h,count,m,p=None):
    return pipe([(pos[0]+r*cos(i*pi/10),pos[1]+r*sin(i*pi/10),pos[2]+i*h/(20*count)) for i in range(20*count+1)],w,m,p,'Helical spring',False,False)
def init():
    global library,vehicle,frame,engine,rear,trans,heading,shop
    library=b.data.collections.new('14 / Touring • complete vehicle')
    s.collection.children.link(library)
    shop=b.data.collections.new('Stage')
    s.collection.children.link(shop)
    group('00 • Datums')
    vehicle=pivot('Car • axle datum')
    move(vehicle,0,lambda q:q['x']+P.wheelbase)
    move(vehicle,1,lambda q:q['y'])
    rot(vehicle,2,lambda q:q['yaw'])
    frame=pivot('Front axle datum',(-P.wheelbase,0,0),vehicle)
    engine=pivot('Motor mount',(P.shaft_x,0,P.shaft_z),frame)
    move(engine,0,lambda q:P.shaft_x-560*q['explode'])
    move(engine,2,lambda q:P.shaft_z+360*q['explode'])
    trans=pivot('Transmission mount',(P.shaft_x,0,P.shaft_z),frame)
    move(trans,1,lambda q:-710*q['explode'])
    rear=pivot('Rear axle',(P.wheelbase,0,P.radius),frame)
    move(rear,2,lambda q:P.radius+q['rearlift'])
    move(rear,0,lambda q:P.wheelbase+390*q['explode'])
    for f,t in [(0,'01 | 14 : 1'),(224,'Clutch'),(258,'Neutral'),(304,'Second'),(368,'Road'),(435,'Bend'),(497,'Stop'),(560,'Reverse'),(650,'Spring test'),(736,'Explode'),(785,'Parts'),(864,'Return')]:
        s.timeline_markers.new(t,frame=f)
init()
