"""Read mechanical instruments from saved transforms, including the car at rest."""
from pathlib import Path
from math import pi,tan
import json,sys
import bpy as b
sys.path.insert(0,str(Path(__file__).parent))
from drive import solve
o=b.data.objects
def location(name):return o[name].location.x*1000
stats={}
def measure(k,delta,tol=1e-4):
    stats[k]=max(abs(delta),stats.get(k,0.0))
    assert abs(delta)<tol,(i,k,delta,tol)
def rot(name):return o[name].rotation_euler
def dial(name):return (1.25*pi-rot(name).x)/(1.5*pi)
s=b.context.scene
for i,q in enumerate(solve()):
    s.frame_set(i)
    a,beta=rot('Upright fl').z,rot('Upright fr').z
    measure('handwheel_rad',rot('Steering wheel').x+(a+beta)*7.25)
    measure('ackermann_identity_mm',2640*(tan(a)-tan(beta))-1450*tan(a)*tan(beta),.001)
    measure('left_rad',a-q['steerl'])
    measure('right_rad',beta-q['steerr'])
    measure('tachometer_rpm',dial('Telltale')*8000-q['rpm'],.001)
    measure('speedometer_kmh',dial('Speedometer')*200-abs(q['wheel'])*.6*pi*.06)
    measure('pedal_to_clutch_mm',(rot('Clutch pedal').y+.4)*3.5/.32-location('Pressure plate'))
    measure('lever_to_sleeve_rad',rot('Manual lever').y+.26*(location('sleeve12')-720.5)/13-.29*(870-location('Reverse sleeve'))/12)
    measure('throwout_mm',location('Throwout')-469+9*q['clutch'])
    measure('shift12_mm',location('sleeve12')-720.5-q['sleeve12'])
    measure('reverse_mm',870-location('Reverse sleeve')-q['reverse'])
    for ax in ('front','rear'):
        z=o['Lift table '+ax+'-1'].location.z*1000+28
        measure(ax+'_pad_mm',z-q[ax+'lift'])
    for k in ('l','r'):
        for axle in ('f','r'):
            u='Hub '+axle+k
            measure('wheel_spin_rad',-rot(u).y-q[axle+k])
path=Path(sys.argv[-1])
path.write_text(json.dumps(dict(frames=865,maxima=stats),indent=2))
print(stats)

