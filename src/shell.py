"""Body buck in mm. Crown, belt, wheel openings and glazing use the same hard points."""
from math import exp
def glassmat(name,color,factor,roughness=.065):
    m=mat(name,color,.48,roughness)
    nodes=m.node_tree.nodes
    L=m.node_tree.links
    tr=nodes.new('ShaderNodeBsdfTransparent')
    tr.inputs[0].default_value=(*color,1)
    mix=nodes.new('ShaderNodeMixShader')
    refl=nodes.new('ShaderNodeBsdfAnisotropic')
    refl.inputs['Color'].default_value=(.97,1,1,1);refl.inputs['Roughness'].default_value=roughness
    fres=nodes.new('ShaderNodeFresnel');fres.inputs[0].default_value=1.48
    add=nodes.new('ShaderNodeMath');add.operation='MULTIPLY_ADD';add.inputs[1].default_value=.47;add.inputs[2].default_value=factor
    L.new(fres.outputs[0],add.inputs[0]);L.new(add.outputs[0],mix.inputs[0])
    L.new(tr.outputs[0],mix.inputs[1]);L.new(refl.outputs[0],mix.inputs[2])
    L.new(mix.outputs[0],nodes.get('Material Output').inputs[0])
    return m
glass=glassmat('Solar windscreen',(.735,.815,.819),.004)
bright=mat('Polished moulding',(.7,.727,.71),.94,.161)
def lerp(a,b,u):return a+(b-a)*u
def interp(table,x):
    for (x1,a),(x2,b) in zip(table,table[1:]):
        if x<=x2:return lerp(a,b,min(1,max(0,(x-x1)/(x2-x1))))
    return table[-1][1]
def beltZ(x):return 858+.027*(x-500)-.000009*(x-1550)**2
def bodyW(x):return 867-24*((x-1310)/2240)**4-24*exp(-((x+844)/181)**2)-22*exp(-((x-3497)/146)**2)
def crown(x):return beltZ(x)+8
def hipY(x,z):
    v=beltZ(x)-z
    return bodyW(x)+interp([(0,-59),(10,-41),(44,-10),(65,-2),(84,0),(151,2),(370,-2),(478,-9),(521,-24),(590,-52),(660,-53)],v)
def row(x,z,d,add=0):return (x,d*(hipY(x,z)+add),z)
def zlow(x):
    delta=min(abs(x),abs(x-2640))
    base=245+60*ramp(350,795,-x)+61*ramp(3005,3495,x)
    if delta<354:return max(base,311+sqrt(354**2-delta**2))
    return base
def marks(x1,x2,n=22):
    return [x1]+[x1+(x2-x1)*j/n for j in range(1,n)]+[x2]
def samples(x1,x2):
    X={round(x,4) for x in marks(x1,x2,65)}
    for a in [0,2640]:
        for j in range(59):
            x=a+354*cos(pi*j/58)
            if x1<=x<=x2:X.add(round(x,4))
        for v in [-355,-354.14,-354.01,354.01,354.14,355]:
            if x1<a+v<x2:X.add(a+v)
    return sorted(X)
group('60 • Body in white',frame)
body=pivot('Panels')
move(body,2,lambda q:1310*q['explode'])
def wing(x,d):
    z=beltZ(x);low=zlow(x);H=z-low
    pts=[(x,d*(bodyW(x)-113),z+7),(x,d*(bodyW(x)-71),z+4),(x,d*(bodyW(x)-55),z-1)]
    for h in [10,41,52,62,67,74,82,116,145]:
        pts.append(row(x,z-h,d))
    for t in [.21,.49,.77,.92,.978,1.0]:
        pts.append(row(x,z-145-(H-145)*t,d))
    pts.append(row(x,low,d,-17))
    return pts
def rounded_path(pts,ratio=.04):
    path=[]
    for j,a in enumerate(pts):
        x=Vector(a)
        path.extend([tuple(x.lerp(Vector(pts[j-1]),ratio)),tuple(x),tuple(x.lerp(Vector(pts[(j+1)%len(pts)]),ratio))])
    return path
def window_shape(pts,m,trim=5):
    sheet('Window pane',pts,m,0)
    if trim:
        path=rounded_path(pts)
        pipe(path,trim+4,rub,closed=True,smooth=False)
        pipe([(x,y+math.copysign(5,y),z) for x,y,z in path],trim,bright,closed=True,smooth=False)
def small(x,z,d):return row(x,z,d,5)
for d in [-1,1]:
    group('61 • Flanks '+str(d),body)
    for x1,x2 in [(-821,477),(480,1555),(1558,2469),(2472,3450)]:
        X=samples(x1,x2)
        surface('Welded skin', [wing(x,d) for x in [X[0]]+X+[X[-1]]],paint,thick=1.4,sub=2,flip=d<0)
    for x in [478.5,1556.5,2470.5]:
        z=beltZ(x)
        pts=[row(x,z-t,d,1) for t in [0,7,17,46,63,84,146] if z-t>zlow(x)]+[row(x,t,d,1) for t in marks(z-149,zlow(x)+5,14)]
        pipe(pts,2.8,satin,smooth=False)
    # Return flanges and rolled wheel openings
    for center in [0,P.wheelbase]:
        q=[]
        for j in range(83):
            a=pi*(1-j/82)
            pts=[]
            for r,w in [(345,-15),(345,5),(348,12),(353,14),(359,13),(365,7),(379,1),(388,-.85)]:
                x=center+cos(a)*r;z=311+sin(a)*r
                pts.append(row(x,z,d,w))
            q.append(pts)
        for idx in [0,-1]:
            q.insert(0 if idx==0 else len(q),[(x,y,zlow(x) if zlow(x)<311 else 248) for x,y,z in q[idx]])
        surface('Rolled wheel opening',q,paint,thick=2,sub=2,flip=d<0)
        pipe([a[0] for a in q],5,rub,smooth=False)
        pipe([a[3] for a in q],2.4,bright,smooth=False)
    for x1,x2 in [(-818,-367),(365,475),(484,1552),(1562,2276),(3006,3449)]:
        xlist=marks(x1,x2,29)
        def rubstrip(x):
            z=476+.009*x
            return [row(x,z+dz,d,dy) for dz,dy in [(22,-4),(22,6),(18,13),(12,16),(-12,16),(-19,13),(-20,-3)]]
        surface('Rubbing strip',[rubstrip(x) for x in xlist],satin,sub=1,thick=1)
        pipe([row(x,487+.009*x,d,17) for x in xlist],2.1,zinc)
    pipe([row(x,260,d,6) for x in marks(368,2272)],12,satin)
    pipe([row(x,272,d,10) for x in marks(371,2269)],3.4,bright)
    for x in [1388,2300]:
        z=beltZ(x)-132;y=hipY(x,z)
        box((x,d*(y+1),z),(168,19,61),rub,bv=8)
        box((x,d*(y+6),z+12),(155,19,29),zinc,bv=7)
        box((x,d*(y+16),z+10),(149,12,24),satin,bv=4)
        box((x,d*(y+23),z+18),(143,4,4),bright,bv=1.8)
        if x==1388:
            cy((x,d*(y+6),z-58),10,11,ss,None,1)
            box((x,d*(y+12),z-58),(3,2,10),bk,bv=.5)
    # turn repeater & side badge
    box((334,d*hipY(334,711),711),(81,15,29),satin,bv=6)
    box((334,d*(hipY(334,711)+8),711),(70,11,20),br,bv=5)
    label('2.0 S',(342,d*(hipY(342,644)+4),644),24,bright,(pi/2,0,0 if d<0 else pi),body)
    if d==1:
        pipe(rounded_path([row(x,z,d,2) for x,z in [(3006,745),(3171,745),(3171,602),(3006,602)]],.075),2,rub,closed=True,smooth=False)
# Bonnet and luggage lid. Edge stamping and twin creases follow longitudinal curvature.
group('62 • Bonnet',body)
bonnet=pivot('Bonnet hinge',(433,0,867))
rot(bonnet,1,lambda q:radians(51)*q['explode'])
def lid(x,hood):
    w=bodyW(x)-113
    pts=[]
    for t,extra in [(0,12),(.28,11),(.60,9),(.64,12),(.66,5),(.68,3),(.70,3),(.76,5),(.95,2),(.988,2),(1,6)]:
        z=crown(x)+extra-2.5-7*(abs(t)**5)
        pts.append((x-(433 if hood else 0),w*t,z-(867 if hood else 0)))
    return [(x,-y,z) for x,y,z in reversed(pts[1:])]+pts
for ishood,x1,x2,p in [(True,-839,426,bonnet),(False,2719,3452,body)]:
    group('62 • Bonnet cap' if ishood else '63 • Deck lid',p)
    X=marks(x1,x2,42);q=[lid(x,ishood) for x in X]
    q.insert(0,[(x,y,z-22) for x,y,z in q[0]])
    q.append([(x,y,z-19) for x,y,z in q[-1]])
    surface('Crown stamping',q,paint,thick=3,sub=2)
    for side in [0,-1]:pipe([v[side] for v in q],2.3,bk,smooth=False)
    if ishood:
        surface('Insulating pad',[[(x-433,y,crown(x)+4-867-20) for y in [-575,-555,555,575]] for x in marks(-532,288,16)],rub,thick=12,sub=1,bv=3)
        for x in [-568,250]:
            pipe([(x-433,y,crown(x)-867-32) for y in [-610,-300,0,300,610]],12,paint)
        for d in [-1,1]:
            pipe([(x-433,d*618,crown(x)-867-22) for x in marks(-698,364,14)],13,paint)
            box((-76,458*d,-36),(139,47,29),fe,bv=6)
        for j in range(-18,19):
            box((-76,j*28,2),(66,10,5),rub,bv=2)
group('64 • Glasshouse',body)
box((477,0,837),(110,1509,59),paint,bv=12)
box((2700,0,896),(193,1393,47),paint,bv=14)
# bounding line near side windows
def sideY(z):return 804-(z-870)*.254
def sidePt(x,z,d,offset=0):return (x,d*(sideY(z)+offset),z)
# windscreen grid, slight barrel in both axes
for front in [True,False]:
    q=[]
    for j in range(17):
        t=j/16
        def wind(u):
            if front:
                x=lerp(423,1030,t)+u*u*lerp(142,50,t)-26*sin(t*pi)
                z=lerp(866,1344,t)+t*(16-27*u*u)
            else:
                x=lerp(2772,2265,t)-u*u*lerp(122,35,t)+32*sin(t*pi)
                z=lerp(925,1342,t)+t*(16-26*u*u)
            return (x,u*sideY(z),z)
        q.append([wind(u) for u in marks(-1,1,32)])
    surface('Laminated screen',q,glass,sub=1,flip=not front)
    path=q[0]+[a[-1] for a in q[1:]]+q[-1][-2::-1]+[a[0] for a in q[-2:0:-1]]
    pipe(path,15,satin,smooth=False,closed=True)
    pipe([(x+(-10 if front else 10),y,z+10) for x,y,z in path],5.5,bright,smooth=False,closed=True)
    if front:
        for x,y in [(0,-256),(0,415)]:
            pipe([(453,y,904),(500,y-222,891),(533,y-302,905)],6,bk,smooth=False)
            pipe([(569,y-464,909),(485,y-212,903),(471,y+83,903)],8,satin)
for d in [-1,1]:
    def ptSide(x,z,u=0):return sidePt(x,z,d,u)
    # A, B, C pillars
    pipe([ptSide(510,866,-3),ptSide(765,1099,-8),ptSide(1087,1324,-6)],28,paint)
    pipe([ptSide(1530,873,-22),ptSide(1589,1331,-25)],42,satin)
    panel=[ptSide(x,z) for x,z in [(2165,1341),(2239,1352),(2684,945),(2752,910),(2451,894),(2390,1011)]]
    sheet('Sail',panel,paint,26,bev=10)
    # infill above doors
    panes=[[(585,884),(1066,1289),(1120,1316),(1534,1324),(1501,901)],[(1576,902),(1608,1325),(2141,1318),(2184,913)],[(2217,915),(2174,1310),(2220,1288),(2504,928)]]
    for vertices in panes:
        window_shape([ptSide(x,z) for x,z in vertices],glass,4)
    sheet('Division post',[ptSide(x,z,1) for x,z in [(1504,885),(1535,1345),(1606,1345),(1577,891)]],satin,18)
    pipe([ptSide(1542,884,13),ptSide(1574,1335,13)],5.2,paint)
    sheet('Rear divider',[ptSide(x,z) for x,z in [(2180,907),(2137,1326),(2178,1323),(2221,905)]],satin,13)
    pipe([ptSide(2198,918,9),ptSide(2155,1326,9)],6,bright)
    sheet('Front pillar reveal',[ptSide(x,z) for x,z in [(503,850),(1076,1342),(1122,1324),(555,859)]],paint,18)
    pts=[ptSide(x,z) for x,z in [(454,858),(775,1135),(1049,1333),(1140,1356),(1830,1362),(2173,1351),(2263,1311),(2655,923)]]
    pipe(pts,23,paint)
    pipe([(x,y+d*19,z+2) for x,y,z in pts],8,bright)
    sheet('Window sill',[(x,y,z) for x,y,z in [ptSide(465,846),ptSide(464,883),ptSide(2591,933),ptSide(2752,885)]],paint,25)
    pipe([ptSide(515,876,10),ptSide(1565,894,10),ptSide(2665,922,10)],12,rub)
    pipe([ptSide(508,867,18),ptSide(1565,886,18),ptSide(2688,913,18)],5.6,bright)
    sheet('Mirror mount',[ptSide(568,880),ptSide(751,1022),ptSide(788,882)],satin,20,bev=6)
    pipe([(707,d*767,919),(686,d*846,915),(676,d*914,939)],21,satin)
    housing=box((688,d*931,968),(111,204,118),rub,bv=28,rot=(0,-.13,-d*.23))
    box((742,d*922,973),(18,181,93),satin,bv=9,rot=(0,-.13,-d*.23))
    box((752,d*920,974),(7,163,81),bright,bv=3.4,rot=(0,-.13,-d*.23))
# roof smooth perimeter datum and gutter
roof=[]
for x,z in [(1020,1346),(1045,1363),(1091,1391),(1218,1414),(1560,1432),(1910,1426),(2126,1414),(2229,1388),(2264,1357),(2275,1340)]:
    roof.append([(x+u*u*(40 if x<1300 else (-30 if x>2030 else 0)),u*694,lerp(z,1340-11*abs((x-1660)/720),abs(u)**4)+5*(1-u*u)) for u in marks(-1,1,20)])
surface('Roof pressing',roof,paint,thick=18,sub=2)
for d in [-1,1]:
    pipe([(x,d*692,z) for x,z in [(1080,1334),(1180,1351),(1650,1358),(2130,1345),(2234,1324)]],11,paint)

