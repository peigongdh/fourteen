"""Read transforms back after Blender reload. No generator imports or frame handlers."""
import bpy as b,sys,json
from math import sin,cos,hypot,pi,atan2,tan
from pathlib import Path
from mathutils import Vector as V
s=b.context.scene
objects=b.data.objects
# The cutaway hides the front wheels. Evaluate them for the road checks as well.
for c in b.data.collections['14 / Touring • complete vehicle'].children:
    c.hide_viewport=False
b.context.view_layer.update()
args=sys.argv[sys.argv.index('--')+1:]
errors={};samples=[];failed=[];gaps={}
def check(key,x,tol):
    errors[key]=max(abs(x),errors.get(key,0))
    if not abs(x)<tol and key not in failed:
        print('OUT',key,f,x,tol,flush=True)
        failed.append(key)
def gap(key,x):
    gaps[key]=min(x,gaps.get(key,1e6))
def angle(k,i=0):return -objects[k].rotation_euler[i]
def at(n):return objects[n].matrix_world.translation.copy()
def delta(o,v):return objects[o].matrix_world@V(v)
prev=None
for f in range(865):
    s.frame_set(f)
    a=angle('Crank');h=angle('Input');tor=angle('Output');c=angle('Carrier',1)
    l,r=(angle('Hub r'+k,1) for k in 'lr')
    check('counter_rad',angle('Counter')+h*4/7,.0002)
    check('cam_rad',angle('Overhead cam')-a/2,.00015)
    check('pinion_rad',angle('Pinion')-tor,.00012)
    check('reduction_rad',c*4-tor,.00012)
    check('average_rad',l+r-2*c,.00006)
    check('spider_rad',angle('Spider1',2)+1.5*(r-c),.00005)
    for k,u in zip('lr',[l,r]):check('axle_rad',angle('Half '+k,1)-u,.00001)
    lift=objects['Pressure plate'].location.x*1000
    check('roll_mm',(r-l)*300+1450*angle('Car • axle datum',2),.008)
    if f<736:
        for i in range(1,5):
            rod='Conrod '+str(i);piston='Piston '+str(i)
            pin=delta('Crank',((i-1)*.102,0,.043*(1 if i in (1,4) else -1)))
            check('crankpin_mm',(pin-at(rod)).length*1000,.015)
            check('wrist_mm',(delta(rod,(0,0,.145))-at(piston)).length*1000,.015)
            for valve in ['Exhaust','Intake']:
                free=237+objects[valve+str(i)].location.z*1000-objects[piston].location.z*1000-38
                gap('valve_piston_axial_mm',free)
                assert free>6
        for k in ['fl','fr','rl','rr']:
            if f<650:check('contact_mm',at('Wheel '+k).z*1000-300,.015)
        check('cardan_a_mm',(delta('Output',(.959,0,0))-at('Cardan')).length*1000,.02)
        check('cardan_b_mm',(delta('Cardan',(hypot(1.696,at("Rear axle").z-.34),0,0))-delta('Pinion',(-.22,0,0))).length*1000,.015)
    if prev is not None:
        dt,di,da=tor-prev[0],h-prev[1],a-prev[2]
        if lift<.0001 and prev[3]<.0001:check('coupled_rad',di-da,.0002)
        gear=1 if f<=253 else 2 if 295<=f<=508 else -1 if 560<=f<=649 else 0
        if gear:check('ratio_rad',di-dt*{1:3.5,2:2.1,-1:-3.5}[gear],.00024)
        if f<650:
            for k in ['fl','fr','rl','rr']:
                p=at('Wheel '+k)
                mid=objects['Upright '+k].matrix_world.to_3x3()@V((-1,0,0))
                last,old,u=prev[4][k]
                travel=(p-last).dot((u+mid).normalized())*1000
                check('wheel_path_mm',travel-(angle('Hub '+k,1)-old)*300,.025)
    prev=(tor,h,a,lift,{k:(at('Wheel '+k),angle('Hub '+k,1),objects['Upright '+k].matrix_world.to_3x3()@V((-1,0,0))) for k in ('fl','fr','rl','rr')})
    if f in (0,112,224,245,272,316,368,448,540,612,650,669,705,794,864):
        samples.append(dict(frame=f,crank=a/(2*pi),input=h/(2*pi),shaft=tor/(2*pi),left=l/(2*pi),right=r/(2*pi),yaw=-angle('Car • axle datum',2),plate_mm=lift,sleeve_mm=objects['sleeve12'].location.x*1000))
    if f==224:
        for turn,target in zip([a,h,tor,l,r],[14,14,4,1,1]):check('fourteen',turn/(2*pi)-target,.00001)
res=dict(frames=865,objects=len(objects),meshes=len(b.data.meshes),polygons=sum(len(o.data.polygons) for o in objects if o.type=='MESH'),maxima=errors,minima=gaps,failures=failed,samples=samples,external=[i.filepath for i in b.data.images if i.source=='FILE' and not i.packed_file])
Path(args[0]).write_text(json.dumps(res,indent=2))
print(errors,gaps,failed,flush=True)
assert not failed and not res['external']
