"""Instrumented suspension bed and curved proving road."""
# Keep light bank, floor and studio camera with the car when a timeline is scrubbed.
rig.parent=frame
s.camera.parent=frame
group('Pads',frame,shop)
for ax in ['front','rear']:
    for d in [-1,1]:
        x=0 if ax=='front' else 2640
        plate=move(pivot('Lift table '+ax+str(d),(x,d*725,0)),2,lambda q:q[ax+'lift']-28)
        box((0,0,0),(422,298,56),fe,plate,9)
        for k in [-1,1]:
            box((0,146*k,-7),(404,10,11),yw,plate,2)
        for j in range(10):
            box((-180+40*j,0,27),(19,265,2),rub,plate,.85)
group('Test circuit',None,shop)
road=col
pave=mat('Basalt asphalt',(.079,.087,.092),.11,.71)
concrete=mat('Formwork',(.312,.312,.287),.06,.72)
chalk=mat('Chalk',(.84,.788,.626),.01,.62)
signal=mat('Marshal orange',(.89,.11,.021),.23,.36)
for m,scale,strength in [(pave,172,.68),(concrete,39,.36)]:
    nodes=m.node_tree.nodes;connect=m.node_tree.links.new
    noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale
    noise.inputs['Detail'].default_value=4.2
    connect(nodes.new('ShaderNodeTexCoord').outputs['Object'],noise.inputs[0])
    bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=strength
    bump.inputs['Distance'].default_value=.0018
    connect(noise.outputs['Fac'],bump.inputs['Height']);connect(bump.outputs['Normal'],nodes.get('Principled BSDF').inputs['Normal'])
    rampn=nodes.new('ShaderNodeValToRGB')
    for e,x in zip(rampn.color_ramp.elements,[.41,1.6]):e.color=(*[val*x for val in m.diffuse_color[:3]],1)
    connect(noise.outputs['Fac'],rampn.inputs['Fac']);connect(rampn.outputs[0],nodes.get('Principled BSDF').inputs[0])
box((-6700,-4000,-63),(200000,200000,126),pave,bv=0)
def stretch(row,mm):return dict(x=row['x']-mm*cos(row['yaw']),y=row['y']-mm*sin(row['yaw']),yaw=row['yaw'])
course=[stretch(rows[0],t) for t in range(-20000,0,500)]+rows[0:341:20]+rows[360:540:3]+[stretch(rows[540],t) for t in range(0,27000,500)]
def offset(q,y,z):return (2640+q['x']-y*sin(q['yaw']),q['y']+y*cos(q['yaw']),z)
for d in [-1,1]:
    def ribbon(name,y,w,z,m):
        surface(name,[[offset(q,d*(y+a),z) for a in [-w/2,w/2]] for q in course],m,flip=d>0)
    ribbon('Edge',2320,86,1.5,chalk)
    ribbon('Edge',2490,38,1.4,yw)
    for z in [428,641]:
        surface('Crash rail',[[offset(q,d*(3940+dy),z+h) for h,dy in [(-102,34),(-60,-28),(0,20),(54,-24),(103,30)]] for q in course],zinc,thick=6,sub=1)
    for i,q in enumerate(course[::4]):
        a=q['yaw']
        box(offset(q,4056*d,375),(117,130,751),fe,bv=7,rot=(0,0,a))
        box(offset(q,3991*d,783),(151,99,97),chalk,bv=4,rot=(0,0,a))
        box(offset(q,3929*d,783),(99,28,66),signal,bv=4,rot=(0,0,a))
    for j,(p,v) in enumerate(zip(course[::2],course[2::2])):
        surface('Paint',[[offset(q,y*d,2) for y in [2608,2985]] for q in [p,v]],signal if j%2 else chalk,flip=d>0)
    for t in range(0,11):
        box((1940-889*t,-1510*d,1.6),(38,180,2.8),chalk,bv=.3)
# ribbed architectural backdrop on outside of bend
for x in range(-30400,20500,3150):
    box((x,5300,3150),(3144,268,6300),concrete,bv=13)
    box((x+1560,5113,2987),(65,121,5980),fe,bv=5)
    for z in [920,4330,5780]:
        box((x,5162,z),(3150,19,17),zinc,bv=3)
    for y in range(4):
        xx=x-1250+y*806
        box((xx,4970,3150),(120,490,6330),al,bv=7,rot=(0,0,.47))
        for z in [2180,4780]:bolt((xx,4713,z),None,1,28,fe,-1)
for j in range(21):
    x=-22400
    y=4500-j*2350
    box((x,y,3230),(511,2351,6459),wallmat,bv=12)
    box((x+312,y,3411),(133,2300,3510),bl,bv=5)
    box((x+401,y,1750),(185,2320,155),signal,bv=8)
    box((x+426,y-1151,3200),(293,127,6450),concrete,bv=9)
    label('%02d'%(j+1),(x+370,y,1070),379,iv,(pi/2,0,pi/2))
for i in range(13):
    x=-19200+i*2917
    box((x,4580,3629),(246,285,7260),framepaint,bv=22)
    box((x,-1200,7058),(207,11779,295),fe,bv=15)
    box((x,-1740,6871),(116,10162,111),strip,bv=18)
sun=b.data.lights.new('Sun','SUN');sun.energy=3.9;sun.angle=.111;sun.color=(1,.88,.69)
obj('Sun',sun,(0,0,6000),rot=(.63,-.24,-.39))
fixture('West',(-10100,-5470,8100),(-9600,-1200,810),(12000,4102),2380,(.65,.801,1))
fixture('Light bank',(-6700,4216,5807),(-7600,0,489),(12300,1761),1640,(1,.84,.62))
road.hide_render=True
road.hide_viewport=True

