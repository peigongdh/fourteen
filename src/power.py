group('10 • Crank & liners',engine)
cr=axis('Crank',(0,0,0),0,lambda q:-q['crank'])
r=P.throw;L=P.rod
for i in range(5):
    x=i*102-51
    cy((x,0,0),25,52,ss,cr,0,0,.7)
    cy((x,0,0),31,19,br,None,0,25,.6)
    cy((x,0,0),36,14,bl,None,0,31,.6)
for i in range(4):
    x=i*102;sgn=1 if i in [0,3] else -1
    cy((x,0,r*sgn),20,39,ss,cr)
    for d in [-1,1]:
        q=x+19*d
        cy((q,0,r*sgn),25,13,fe,cr,0,0,1.8)
        box((q,0,sgn*r*.43),(13,48,58),fe,cr,4)
        a0=pi*1.5 if sgn==1 else pi*.5
        turn((q,0,0),[(-7,73),(7,73),(7,11),(-7,11)],fe,cr,0,1.6,45,'Counterweight',(a0-.84,a0+.84))
        turn((q,0,0),[(-7.3,67),(7.3,67),(7.3,60),(-7.3,60)],ss,cr,0,.35,40,'Balance rim',(a0-.75,a0+.75))
    rod=obj('Conrod %d'%(i+1),None,(x,0,0))
    piston=pivot('Piston %d'%(i+1),(x,0,0))
    def motion(q):return cylinder(q['crank'],i)
    move(rod,1,lambda q:motion(q)[0])
    move(rod,2,lambda q:motion(q)[1])
    rot(rod,0,lambda q:motion(q)[3])
    move(piston,2,lambda q:motion(q)[2])
    cy((0,0,0),28,22,al,rod,0,20.6,1.3)
    cy((0,0,0),22,24,br,rod,0,20,.36)
    cy((0,0,L),17,22,al,rod,0,11,.8)
    box((0,0,73),(13,14,119),al,rod,2)
    for d in [-1,1]:
        box((0,d*8,72),(20,5,121),ss,rod,1.7,(d*.041,0,0))
        box((0,d*26,-2),(18,11,22),al,rod,2)
        bolt((0,d*26,-13),rod,2,5,fe,-1)
    cy((0,0,0),11,85,ss,piston,0,6,.5)
    # stepped piston with compression rings
    turn((0,0,0),[(-20,41.4),(-18,42.4),(11,42.4),(13,41.7),(14,41.7),(16,42.4),(36,42.4),(38,40),(38,34),(35,31),(35,0),(28,0),(28,37),(-20,37)],al,piston,2,.48,100,'Crown')
    for z,w in [(17,4.2),(24,2.2),(30.5,2.2)]:
        cy((0,0,z),42.81,w,bk,piston,2,41,.24)
        cy((0,0,z+.2),42.92,w*.48,ss,piston,2,42,.13)
    for d in [-1,1]:cy((d*42.45,0,0),10.3,.4,bk,piston,0,0,.16)
    # windows on the camera side
    for rr,m,z1,z2 in [(46,ss,75,232),(50,bl,78,230),(51,br,228,234),(51,br,75,81)]:
        turn((x,0,0),[(z1,rr),(z2,rr),(z2,43),(z1,43)],m,None,2,.58,64,'Section liner',(.23,pi-.23))
    for d in [-1,1]:
        box((x+d*45.5,11,154),(6,2,156),red,bv=.32)
cy((-86,0,0),39,22,fe,cr)
for x in [-98,-92,-86,-80,-75]:cy((x,0,0),44,2.4,ss,cr,0,35,.42)
cy((-100,0,0),38,4,br,cr)
bolts((-102,0,0),cr,0,27,6,4,-1)
cy((-107,0,0),15,11,ss,cr,0,6,.8,6)
box((-105,0,33),(3,5,13),red,cr,.4)

group('11 • SOHC / eight valves',engine)
camshaft=axis('Overhead cam',(0,0,348),0,lambda q:-q['crank']*.5)
cy((140,0,0),11,465,ss,camshaft)
for x in range(-51,358,102):
    cy((x,0,348),18,16,br,None,0,11,.42)
    turn((x,0,348),[(-8,23),(8,23),(8,18),(-8,18)],al,None,0,.6,48,'Cam cap',(0,pi))
    for d in [-1,1]:
        box((x,d*22,345),(15,13,11),al,bv=2)
        bolt((x,d*22,352),None,2,4)
for i in range(4):
    for ex in [False,True]:
        x=i*102+(19 if ex else -19)
        t=-pi/2+((0,3,1,2)[i]+(1.5 if ex else 2.5))*pi*.5
        lobes=[]
        for a in [-7.5,-7,7,7.5]:
            lobes.append([pt(0,x+a,16+valve((j*pi/40)*2+(1.5 if ex else 2.5)*pi,ex),t+j*pi/40) for j in range(80)])
        surface('Inlet cam' if not ex else 'Exhaust cam',lobes,fe,camshaft,2,0,True,True,.38)
        t0=pivot(('Exhaust' if ex else 'Intake')+str(i+1),(x,0,0))
        def lift(q):return cylinder(q['crank'],i)[5 if ex else 4]
        move(t0,2,lambda q:-lift(q))
        cy((0,0,283),3.8,91,ss,t0,2)
        turn((0,0,238),[(-1,14),(1,16),(3,16),(7,6),(13,4),(13,0),(-1,0)],ss,t0,2,.58)
        cy((0,0,329),15.5,6,al,t0,2)
        cy((0,0,321),13,5,fe,t0,2)
        cy((x,0,271),9,37,br,None,2,4)
        cy((x,0,275),16,5,fe,None,2,8)
        coil=pivot('Valve return',(x,0,278))
        animate(coil,'scale',2,lambda q:1-lift(q)/40)
        spring((0,0,0),12.5,1.85,40,6,ss,coil)
    # spark plug
    x=i*102
    plug=pivot('Plug',(x,20,232))
    plug.rotation_euler.x=-.68
    for h,rr,l,m,n in [(9,5.8,16,ss,32),(24,8.6,14,ss,6),(42,5.5,22,iv,32),(58,8,16,bk,32)]:cy((0,0,h),rr,l,m,plug,2,0,.4,n)
    for h in range(34,51,4):cy((0,0,h),6.5,1.8,iv,plug,2)
    pipe([(x,56,280),(x,92,321),(x,99,340),(-33+i*7,104,322+i*6),(-47,100+9*i,222)],4.1,rub)
# Timing drive, continuous return belt represented by its smooth outer surface
for z,rs,t,n in [(0,32,cr,20),(348,64,camshaft,40)]:
    cy((-125,0,0),rs-3,19,fe,t,0,8,.85)
    cy((-122,0,0),15,40,al,t)
    for j in range(n):
        a=j*TAU/n
        box(circ((-125,0,0),0,rs-2,a),(20,4,5),ss,t,.45,(a,0,0))
    cy((-136,0,0),rs,2.3,br,t,0,rs-6)
    bolts((-135,0,0),t,0,rs*.68,6,rs*.095,-1)
    box((-137,0,rs-4),(3,4,8),red,t,.45)
a=asin(32/348)
belt=[(r*cos(t),z+r*sin(t)) for r,z,start,arc in [(66,348,-a,pi+2*a),(34,0,pi+a,pi-2*a)] for t in [start+j*arc/72 for j in range(73)]]
surface('Timing belt',[[(x,y,z) for y,z in belt] for x in [-134,-116]],rub,thick=3,cyclic=True)
for d in [-1,1]:
    box((153,55*d,229),(423,14,12),al,bv=2)
    for x in range(-51,358,102):bolt((x,55*d,235),None,2,5)
group('12 • Iron casting & cam cover',engine)
# split block sides leave the bore and crank space hollow
for d in [-1,1]:
    box((153,d*64,150),(426,21,139),bl,bv=5)
    box((153,d*84,-7),(426,13,179),bl,bv=5)
    box((153,d*75,79),(426,30,19),bl,bv=4)
    for x in range(-52,360,51):
        box((x,d*77,149),(9,12,151),bl,bv=2)
        box((x,d*92,-9),(8,9,177),bl,bv=2)
    for z,w,h,m in [(221,82,9,fe),(229,86,8,ss),(263,85,61,al),(301,86,12,al),(310,83,7,rub),(321,83,12,bl),(357,76,68,bl)]:
        box((153,d*(w-7),z),(430,14,h),m,bv=3)
    for x in range(-51,358,51):bolt((x,d*80,327),None,2,5)
for x in [-66,372]:
    box((x,0,307),(11,157,162),bl,bv=4)
    box((x,0,127),(10,149,180),bl,bv=3)
box((153,0,392),(442,152,27),bl,bv=10)
for i in [-1,1]:
    for j in range(3):box((164,(42+j*9)*i,405),(357,4,4),al,bv=1.6)
label('F O U R T E E N     •     2 0 0 0',(179,0,406),19,iv)
cy((-27,0,411),28,14,bk,None,2,0,2)
for j in range(20):
    a=j*pi/10;box(circ((-27,0,412),2,27,a),(5,3,10),rub,None,.9,(0,0,a))
for x in [0,102,204,306]:
    turn((x,0,0),[(75,50),(221,50),(221,43),(75,43)],fe,None,2,.34,72,'Liner',(-pi-.23,.23))
box((151,0,-102),(442,195,13),fe,bv=4)
box((151,0,-120),(429,174,30),bk,bv=7)
box((251,0,-146),(208,171,57),fe,bv=11)
for d in [-1,1]:
    for x in range(-51,358,34):bolt((x,d*92,-109),None,2,4,ss,-1)
for x in range(180,331,21):box((x,0,-173),(8,132,6),fe,bv=2)
# clutch
group('20 • Clutch',engine)
cy((399,0,0),104,24,fe,cr,0,0,2.2,128)
cy((382,0,0),41,22,al,cr)
cy((385,0,0),95,5,ss,cr,0,87,1)
cy((385,0,0),76,5,br,cr,0,70,.5)
bolts((386,0,0),cr,0,61,10,6,-1)
for j in range(90):
    a=j*2*pi/90
    box(circ((395,0,0),0,105,a),(11,6,4.4),al,cr,.6,(a,0,0))
plate=pivot('Pressure plate',p=cr)
move(plate,0,lambda q:3.5*q['clutch'])
cy((429,0,0),93,12,ss,plate,0,43)
for j in range(9):
    a=j*pi*2/9
    box(circ((428,0,0),0,97,a),(35,12,24),red,cr,3,(a,0,0))
    bolt(circ((446,0,0),0,96,a),cr,0,5)
cy((444,0,0),95,7,red,cr,0,71,1.2)
for j in range(18):
    a=j*pi/9
    tab=pivot('Diaphragm',circ((445,0,0),0,77,a),cr);tab.rotation_euler.x=a
    tab.rotation_mode='XYZ'
    leaf=pivot('Spring leaf',p=tab)
    rot(leaf,2,lambda q:-.37+.19*q['clutch'])
    box((0,-25,0),(3,51,8),ss,leaf,.85)
release=move(pivot('Throwout'),0,lambda q:469-9*q['clutch'])
cy((0,0,0),37,13,fe,release,0,20,1.4)
cy((-6,0,0),34,5,ss,release,0,20)
box((0,48,0),(11,35,12),fe,release,2)
group('21 • 4MT / constant mesh',trans)
drive=axis('Input',(0,0,0),0,lambda q:-q['input'])
lay=axis('Counter',(0,0,-99),0,lambda q:-q['lay'])
main=axis('Output',(0,0,0),0,lambda q:-q['main'])
disc=move(pivot('Friction',p=drive),0,lambda q:q['clutch']*1.5)
for x,w,rr,m in [(413,4,90,bk),(417,4,87,br),(421,4,90,bk)]:
    cy((x,0,0),rr,w,m,disc,0,32,.8)
cy((417,0,0),36,13,fe,disc,0,14)
for j in range(6):
    a=j*pi/3
    box(circ((417,0,0),0,44,a),(13,12,26),br,disc,2,(a,0,0))
cy((477,0,0),15,124,ss,drive)
cy((729,0,0),14,381,ss,main)
cy((680,0,0),13,391,al,lay)
for idx,(x,n,m) in enumerate([(515,24,br),(612,30,fe),(671,36,al),(770,44,br)]):
    pin=drive if not idx else axis('Free '+str(4-idx),(0,0,0),0,lambda q:-q['input']/G.ratio(4-idx))
    gear((x,0,0),n,3,28,m,pin,-pi/2)
    gear((x,0,0),66-n,3,28,m,lay,pi/2+pi/(66-n))
    for d in [-1,1]:
        for t in (pin,lay):cy((x+d*16,0,0),19,3,ss,t,0,14,.44)
    d=1 if idx%2==0 else -1
    cy((x+d*20,0,0),25,10,fe,pin,0,15,.7)
    for j in range(24):
        a=j*pi/12
        box(circ((x+d*25,0,0),0,23,a),(9,5,3),ss,pin,.42,(a,0,0))
    cy((x+d*30,0,0),28,5,br,pin,0,19)
for x,k in [(563.5,'sleeve34'),(720.5,'sleeve12')]:
    hub=move(pivot(k,p=main),0,lambda q:x+q.get(k,0))
    cy((x,0,0),23,30,fe,main,0,14)
    for u,w,rr,m in [(-9,5,34,br),(0,13,31,ss),(9,5,34,br)]:
        cy((u,0,0),rr,w,m,hub,0,22,.65)
    fork=move(pivot('Selector '+k),0,lambda q:x+q.get(k,0))
    turn((0,0,0),[(-4,41),(4,41),(4,32),(-4,32)],red,fork,0,.6,64,'Shift fork',(-.3,pi+.3))
    box((0,0,55),(14,17,37),red,fork,2)
    cy((0,0,73),10,27,br,fork)
cy((694,0,73),5,405,ss)


# Reverse dog, constant mesh idler and reverse free wheel
z=-(99**2+84**2-57**2)/198
y=-sqrt(84**2-z*z)
a=atan2(z,y);b0=atan2(z+99,y)
idle=axis('Reverse idler',(834,y,z),0,lambda q:q['lay']*18/20)
rev=axis('Reverse free',(0,0,0),0,lambda q:q['input']/3.5)
ip=b0+pi+pi/20
gear((834,0,0),18,3,19,fe,lay,b0)
gear((0,0,0),20,3,19,br,idle,ip)
gear((834,0,0),36,3,19,fe,rev,a-((pi-20*(a+pi-ip))/36))
cy((834,y,z),11,61,ss)
dog=move(pivot('Reverse sleeve',p=main),0,lambda q:870-q['reverse'])
cy((0,0,0),27,22,br,dog,0,14)
cy((849,0,0),21,11,ss,rev,0,14)
forkR=move(pivot('Reverse fork'),0,lambda q:870-q['reverse'])
box((0,0,48),(11,12,44),red,forkR,2)
for x in [489,890]:
    for z in [0,-99]:
        cy((x,0,z),25,11,ss,None,0,16,.5)
        cy((x,0,z),30,10,fe,None,0,25,.45)
group('22 • Gear case',trans)
for x1,x2,rr,z in [(462,894,94,0),(488,892,80,-91),(896,938,46,0)]:
    turn((0,0,z),[(x1,rr),(x2,rr),(x2,rr-7),(x1,rr-7)],al,None,0,2,80)
    for x in range(x1,x2,50):
        cy((x,0,z),rr+4,5,al,None,0,rr-2,1.1)
for d in [-1,1]:
    for z in [-110,-49,-15,21]:
        box((685,d*(82 if z==-110 else 95),z),(414,10,7),al,bv=2)
for x in [494,889]:
    for z in [0,-94]:cy((x,0,z),88,8,al,None,0,30)
    bolts((x-5,0,0),None,0,82,12,5,-1)
turn((0,0,0),[(376,126),(405,126),(459,109),(499,98),(499,89),(454,101),(395,119),(376,119)],al,None,0,1.4)
cy((378,0,0),136,11,al,None,0,120)
bolts((384,0,0),None,0,129,14,4.9)
box((682,0,99),(318,98,32),fe,bv=8)
box((805,0,131),(102,81,45),al,bv=6)
cy((1024,0,133),13,428,fe)
box((1198,0,136),(123,89,51),fe,bv=11)
gearstick=pivot('Manual lever',(1215,0,151))
rot(gearstick,1,lambda q:-.26*q['sleeve12']/13-.26*q.get('sleeve34',0)/13+.29*q['reverse']/12)
rot(gearstick,0,lambda q:.19-.39*q['reverse']/12-.19*abs(q.get('sleeve34',0))/13)
cy((0,0,114),9,227,ss,gearstick,2)
turn((0,0,248),[(-26,12),(-7,26),(12,27),(24,21),(25,0),(-26,0)],rub,gearstick,2,4)
cy((0,0,274),16,2,br,gearstick,2)
label('1 3',(0,5,275.2),10,bk,p=gearstick)
label('2 4 R',(0,-6,275.2),8,bk,p=gearstick)
group('30 • Open final drive',rear)
pinion=axis('Pinion',(0,0,0),0,lambda q:-q['main'])
carrier=axis('Carrier',(0,0,0),1,lambda q:-q['case'])

bevelgear(pinion,0,-1,27,108,12,.80,br,0,4.3)
cy((-117,0,0),18,27,ss,pinion)
bevelgear(carrier,1,1,108,27,48,.80,br,-pi/2+pi/48,4.3)
cy((0,33,0),83,9,fe,carrier,1,31,1.2,112)
cy((0,26,0),78,6,al,carrier,1,64,.62,96)
bolts((0,22,0),carrier,1,71,12,5,-1)
cy((0,-41,0),55,10,fe,carrier,1,24,.87)
cy((0,-48,0),52,5,ss,carrier,1,43,.6)
bolts((0,-51,0),carrier,1,47,8,4,-1)
for a in [0,pi]:
    box(circ((0,-6,0),1,49,a),(26,64,13),fe,carrier,3,(0,a,0))
    bolt(circ((0,-4,0),1,56,a),carrier,2,6,br,1 if a==0 else -1)
for d in [-1,1]:

    spider=axis('Spider'+str(d),(0,0,0),2,lambda q:1.5*d*(q['rr']-q['case']),carrier)
    bevelgear(spider,2,d,18,27,12,.68,br,0,2.7)
    cy((0,0,35*d),13,9,ss,carrier,2)
    cy((0,0,42*d),8,13,br,carrier,2)
    cy((0,0,13*d),7,26,ss,carrier,2)
cy((-162,0,0),18,92,ss,pinion)
group('31 • Bridge casting',rear)
turn((0,0,0),[(-112,47),(-81,91),(-55,122),(44,128),(67,99),(105,48),(105,37),(56,88),(39,119),(-46,113),(-71,82),(-101,39)],fe,None,1,2)
turn((0,0,0),[(-179,40),(-136,47),(-88,77),(-82,67),(-130,39),(-179,32)],fe,None,0,1.3)
cy((0,42,0),133,11,fe,None,1,119,2)
bolts((0,48,0),None,1,126,16,5)
for d in [-1,1]:
    cy((0,365*d,0),36,580,fe,None,1,22,2)
    for y0 in [105,142,460,569,618,645]:cy((0,d*y0,0),42,13,fe,None,1,34,2)
group('32 • Dual Cardan',frame)
tube=rot(pivot('Tube axis',(P.prop_front,0,P.shaft_z)),1,lambda q:q['beta'])
move(tube,1,lambda q:530*q['explode'])
joint=axis('Cardan',(0,0,0),0,lambda q:q['joint'],tube)
length=P.prop_back-P.prop_front
cy((length/2,0,0),36,length-182,fe,joint,0,30,1.6)
for d in [-1,1]:
    center=0
    endfork=joint if d==-1 else move(pivot('Slip joint',p=joint),0,lambda q:hypot(length,P.shaft_z-P.radius-q['rearlift']))
    hub=main if d==-1 else pinion
    pivotx=P.prop_front-P.shaft_x if d==-1 else P.prop_back-P.wheelbase
    cy((pivotx+39*d,0,0),48,12,fe,hub,0,17)
    cy((pivotx+46*d,0,0),45,6,ss,hub,0,17)
    bolts((pivotx+32*d,0,0),hub,0,39,6,4,-d)
    for side in [-1,1]:
        box((pivotx+d*18,side*29,0),(40,12,32),al,hub,5)
        cy((pivotx,side*29,0),16,14,al,hub,1)
        cy((pivotx,side*35,0),10,6,fe,hub,1)
        box((center-18*d,0,side*29),(43,32,12),al,endfork,5)
        cy((center,0,side*29),16,14,al,endfork,2)
        cy((center,0,side*35),10,6,fe,endfork,2)
    cy((pivotx,0,0),10,60,br,hub,1)
    cy((center,0,0),10,60,br,endfork,2)
    cy((center-d*60,0,0),27,60,al,endfork)
    cy((center-d*99,0,0),39,23,ss,endfork)
    for u in [119,126,136]:cy((center-d*u,0,0),37,4,br,endfork)
for j in range(14):
    a=TAU*j/14
    box(circ((172,0,0),0,36,a),(78,2,4),ss,joint,.5,(a,0,0))
box((532,0,36),(305,8,1),yw,joint,.32)
# half shafts and steerable hubs
hubs={};wheels={}
for sign,key in [(-1,'l'),(1,'r')]:
    group('33 • Half shaft '+key,rear)
    wh=axis('Half '+key,(0,0,0),1,lambda q:-q['r'+key])
    bevelgear(wh,1,sign,27,18,18,.68,ss,pi/18,2.65)
    cy((0,sign*336,0),15,630,ss,wh,1)
    for y,rr,w,m in [(34,21,16,fe),(52,17,23,ss),(71,20,9,br),(88,21,22,fe),(636,28,31,br)]:
        cy((0,sign*y,0),rr,w,m,wh,1)
    box((0,sign*340,15),(6,436,1.4),br,wh,.5)
    for axle in 'fr':
        code=axle+key
        group('4'+str('fl fr rl rr'.split().index(code))+' • Hub '+code,frame)
        h=hubs[code]=pivot('Upright '+code,(0,sign*P.track/2,P.radius if axle=='f' else 0),frame if axle=='f' else rear)
        if axle=='f':
            rot(h,2,lambda q:q['steer'+key])
            move(h,2,lambda q:P.radius+q['frontlift'])
        shaft=axis('Hub '+code,(0,0,0),1,lambda q:-q[code],h)
        cy((0,-sign*46,0),40,84,fe,shaft,1,0,1.4)
        cy((0,-sign*58,0),106,6,ss,shaft,1,43)
        cy((0,-sign*43,0),106,6,ss,shaft,1,43)
        cy((0,-sign*49,0),62,34,fe,shaft,1,35)
        for j in range(36):
            a=j*pi/18
            box(circ((0,-sign*51,0),1,81,a),(5,11,43),al,shaft,1,(0,a,0))
        cy((0,-sign*28,0),72,10,al,shaft,1,36)
        box((96,-sign*49,0),(41,55,93),red,h,10)
        for z in [-29,29]:cy((96,-sign*79,z),17,11,fe,h,1)
        for z in [-24,24]:bolt((96,-sign*20,z),h,1,6,ss,sign)
        w=wheels[code]=move(pivot('Wheel '+code,p=shaft),1,lambda q:sign*540*q['explode'])
        if axle=='r':
            group('34 • Outboard bearing '+key,rear)
            cy((0,sign*634,0),54,17,al,None,1,29,2)
            bolts((0,sign*623,0),None,1,44,8,5,-sign)

