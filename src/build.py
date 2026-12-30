"""Blender --background --factory-startup -P src/build.py -- OUT [drive|car|...]."""
import sys,os
from pathlib import Path
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from drive import *
args=sys.argv[sys.argv.index('--')+1:]
root=Path(args[0]).resolve()
root.mkdir(exist_ok=True,parents=True)
mode=args[1] if len(args)>1 else 'car'
rows=solve()
print('Motion',validate(rows),flush=True)
if mode=='bench':rows=gearbox_bench()
def use(name):
    file=src/(name+'.py')
    exec(compile(file.read_text(),str(file),'exec'),globals())
def parts_lens(camera,drive=False):
    # Save the framing in the native camera too. Expand ahead of the rising bonnet.
    data=camera.data
    for f,open_fraction in [(0,0),(736,0),(781,1),(817,1),(864,0)]:
        if drive:
            data.ortho_scale=4.56+1.32*open_fraction
            data.shift_y=.044
            data.keyframe_insert(data_path='ortho_scale',frame=f)
        else:
            data.lens=62-21*open_fraction
            data.shift_y=.092*open_fraction
            for prop in ['lens','shift_y']:data.keyframe_insert(data_path=prop,frame=f)
    s.frame_set(0)
def assemble():
    for name in ['forge','power','wheels']:
        use(name)
        print(name,len(b.data.objects),flush=True)
    if mode not in ('drive','bench'):
        for name in ['chassis','shell','cabin','detail','studio','road']:use(name);print(name,len(b.data.objects),flush=True)
    else:
        group('Studio',None,shop)
        light('Key',(0,-1800,2500),(1000,0,250),(4000,1050),155,(1,.95,.85))
        light('Glint',(1700,850,1570),(1400,0,200),(3700,450),147,(.8,.91,1))
        light('Side',(-1700,-610,740),(100,0,390),(400,1600),72,(1,.88,.7))
        box((0,0,-40),(60000,60000,80),floor,bv=0)
        s.camera=cam('Power',(-1690,-4700,2900),(1210,0,280),4120)
    s.frame_set(0)
    for area in b.context.screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.region_3d.view_perspective='CAMERA'
            sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.clip_end=300
    print('Built',len(b.data.objects),flush=True)
    if mode in ('drive','bench'):
        if mode=='bench':
            s.timeline_markers.clear()
            for i,t in enumerate(['1','2','3','4','N','R']):s.timeline_markers.new(t,frame=i*80)
            s.camera=cam('Gears',(-170,-1200,660),(376,0,305),860)
        else:
            parts_lens(s.camera,drive=True)
            for o in list(shop.all_objects):
                if o.type in ('CAMERA','LIGHT'):o.parent=frame
        for c in library.children:
            if c.name.startswith(('12','22','31','40','41','45 • Tyre f')):
                c.hide_render=True;c.hide_viewport=True
        b.ops.wm.save_as_mainfile(filepath=str(root/('GearLab.blend' if mode=='bench' else 'Drive.blend')),compress=True)
        for c in library.children:
            if c.name.startswith(('12','22','31','40','41','45 • Tyre f')):c.hide_render=True
        s.render.resolution_percentage=60;s.cycles.samples=4
        s.render.filepath=str(root/(mode+'.png'))
        b.ops.render.render(write_still=True)
    else:use('save')
assemble()
