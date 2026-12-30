"""Render a reproducible shot or a sequence with its camera record."""
import bpy as b,sys,time,hashlib,json,math,os
from pathlib import Path
from mathutils import Vector as V
from math import pi,cos,sin
args=sys.argv[sys.argv.index('--')+1:]
root,temp=map(Path,args[:2])
shots=args[2:]
s=b.context.scene
objects=b.data.objects
library=b.data.collections['14 / Touring • complete vehicle']
shop=b.data.collections['Stage']
s.render.use_persistent_data=True
s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.image_settings.compression=20
s.cycles.use_denoising=True
s.cycles.device='GPU'
try:
    c=b.context.preferences.addons['cycles'].preferences
    c.compute_device_type='METAL';c.refresh_devices()
    for d in c.devices:d.use=d.type=='METAL'
    if not any(d.type=='METAL' for d in c.devices):s.cycles.device='CPU'
except Exception:s.cycles.device='CPU'
# Rebuild probes use a fixed CPU path; low-sample GPU denoising can differ between runs.
if shots and all(a.startswith('probe:') for a in shots):
    s.cycles.device='CPU'
    s.cycles.use_denoising=False
    s.cycles.use_adaptive_sampling=False
    s.cycles.seed=17
    s.cycles.use_animated_seed=False
    s.render.threads_mode='FIXED';s.render.threads=5
power='Power' in objects
gray=b.data.materials.new('Porcelain')
gray.use_nodes=True
gray.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=(.34,.37,.39,1)
def show(prefixes):
    for c in library.children:
        c.hide_render=any(c.name.startswith(x) for x in prefixes)
def camera(label,parent):
    c=b.data.cameras.new(label)
    o=b.data.objects.new(label,c)
    s.collection.objects.link(o);o.parent=parent
    return o
follow=camera('Travel',objects['Front axle datum'])
fixed=camera('Tripod',None)
# Clay override makes all glazing opaque. Relight the enclosed cockpit from inside.
inside=None
if any(a.startswith('clay:Interior:') for a in shots):
    fill=b.data.lights.new('Cabin softbox','AREA')
    fill.energy=17;fill.shape='DISK';fill.size=.52
    inside=b.data.objects.new('Cabin softbox',fill)
    s.collection.objects.link(inside);inside.parent=follow
    inside.location=(.04,.12,.06);inside.hide_render=True
def look(o,pos,aim,width,lens=0,shift=0):
    o.location=V(pos)*.001
    o.rotation_euler=(V(aim)-V(pos)).to_track_quat('-Z','Y').to_euler()
    o.data.type='PERSP' if lens else 'ORTHO'
    if lens:o.data.lens=lens
    else:o.data.ortho_scale=width/1000
    o.data.clip_start=.006;o.data.clip_end=150;o.data.shift_y=shift
    s.camera=o
def ease(u):return .5-.5*cos(pi*u)
def equipment(key,u):
    hide=['12','22','31','40','41','45 • Tyre f']
    if key in ('Gear','Shift','Engine','Firing'):hide+=['30','32','33','34','42','43','45']
    show(hide)
    # The studio photographs and slow first-gear traverse use fixed lamps.
    # Follow the transmission for long-travel tracking close-ups.
    for lamp in shop.all_objects:
        if lamp.type=='LIGHT':
            lamp.parent=objects['Front axle datum'] if key in ('Shift','Split') else None
    v=ease(u)
    if key in ('Engine','Firing'):look(follow,(-951+639*v,-1650,843),(-76,0,505),1100-109*v)
    if key in ('Gear','Shift'):look(follow,(-256+408*v,-1201,707),(363+81*v,0,308),790-111*v)
    if key in ('Diff','Split'):look(follow,(3400,-310+290*v,488),(2637,0,297),356-54*v)
    if key in ('Chain','Prop'):look(follow,(-1760+1948*v,-4600,2630),(1190+110*v,0,304),4220)
    if key=='Belt':look(follow,(-1800,-656,947),(-294,0,511),822)
FILMS={'Firing':(0,64),'Shift':(218,120),'Split':(440,72),'Chain':(0,225)}
STILLS={'Engine':3,'Gear':244,'Diff':224,'Prop':6,'Belt':8,'Shift':330,'Split':443}
if not power:
    exec(compile(Path(__file__).with_name('angles.py').read_text(),'angles.py','exec'))
for job in shots:
    stage,shot,sw,ns=job.split(':')
    if inside:inside.hide_render=not(stage=='clay' and shot=='Interior')
    movie=stage=='motion'
    width=int(sw);folder=temp/shot if movie else root/stage
    folder.mkdir(parents=True,exist_ok=True)
    s.render.resolution_x=width;s.render.resolution_y=width*9//16
    s.cycles.samples=int(ns);s.cycles.max_bounces=4 if movie else 7
    s.view_layers[0].material_override=gray if stage=='clay' else None
    first,n=FILMS[shot] if movie else (STILLS[shot],1)
    data=[]
    for i in range(n):
        u=i/(n-1) if movie else .44
        f=first+i
        if shot=='Split':f=first+i*.16666667
        if power:equipment(shot,u)
        else:exterior(shot,u,f)
        s.frame_set(int(f),subframe=f-int(f))
        name=(f'{i:04}' if movie else shot)+'.png'
        dest=folder/name
        s.render.filepath=str(dest)
        if not dest.exists():b.ops.render.render(write_still=True)
        h=hashlib.sha256(dest.read_bytes()).hexdigest()
        data.append(dict(frame=f,sha256=h,position=list(s.camera.matrix_world.translation),rotation=list(s.camera.matrix_world.to_quaternion()),lens=s.camera.data.lens,ortho=s.camera.data.ortho_scale,projection=s.camera.data.type,shift=s.camera.data.shift_y))
    (root/'checks'/(stage+'-'+shot+'.json')).write_text(json.dumps(dict(shot=shot,width=width,samples=int(ns),views=data),indent=1))
    print('DONE',job,flush=True)
