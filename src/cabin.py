# 1980s interior. Work in passenger envelope coordinates, X points to the trunk.
group('70 • Upholstery',body)
wool=mat('Sand velour',(.304,.218,.134),.01,.73,True)
tweed=mat('Basket weave',(.438,.327,.211),.02,.74,True)
seam=mat('Cocoa piping',(.154,.101,.061),.06,.59,True)
vinyl=mat('Dash vinyl',(.038,.037,.035),.02,.5,True)
leather=mat('Espresso',(.064,.039,.021),.04,.43,True)
carpet=mat('Loop pile',(.082,.062,.048),.01,.85,True)
ink=mat('Dials',(.005,.007,.008),.01,.4)
wood=mat('Elm',(.193,.078,.026),.12,.24,True)
mark=mat('Needle orange',(.98,.176,.024),.18,.32)
glow=mat('Warmed ivory',(.85,.747,.47),.09,.5)
lcd=mat('Digital green',(.23,.71,.464),.13,.41)
def softly(pos,size,m,p=None,bv=15,rot=(0,0,0)):
    o=box(pos,size,m,p,bv,rot)
    if bv:
        o.modifiers[0].segments=5
        for poly in o.data.polygons:poly.use_smooth=True
        o.modifiers.new('Trim normals','WEIGHTED_NORMAL')
    return o
def writing(t,pos,sz,m,p=None):return label(t,pos,sz,m,(pi/2,0,pi/2),p)
def seat(x,y,front=True):
    unit=pivot('Bucket' if front else 'Split bench',(x,y,0))
    for d in [-1,1]:
        box((0,d*183,332),(396,32,63),fe,unit,7)
        box((0,d*183,374),(370,32,24),zinc,unit,5)
        box((124,d*183,412),(204,38,95),vinyl,unit,11)
        cy((184,d*235,488),43,44,vinyl,unit,1,0,6)
        cy((184,d*253,488),32,19,satin,unit,1,0,5)
        softly((4,d*220,480),(464,103,127),wool,unit,39,(0,.08,0))
    softly((0,0,445),(490,506,104),wool,unit,42)
    for i in range(9):
        softly((-19,(i-4)*39,493),(458,41,43),tweed,unit,17,(0,.085,0))
    for i in [0,1]:
        pipe([(-140+i*180,u,510-i*13) for u in [-167,0,167]],1.5,seam,unit)
    back=pivot('Backrest',(186,0,472),unit)
    back.rotation_euler.y=.216 if front else .271
    softly((19,0,271),(106,503,561),wool,back,51)
    softly((-27,0,292),(55,372,478),tweed,back,25)
    for i in range(9):
        softly((-54,(i-4)*39,281),(41,41,430),tweed,back,18)
        for j in range(12):box((-74,(i-4)*39+14,100+j*33),(1,1.4,19),wool,back,.3)
    for h in [97,356,467]:
        pipe([(-75,-176,h),(-76,0,h-3),(-75,176,h)],1.65,seam,back)
    for d in [-1,1]:
        softly((-20,d*217,250),(144,105,526),wool,back,48,(d*.034,.045,0))
        pipe([(-74,d*188,16),(-85,d*190,146),(-77,d*190,430),(-51,d*176,512)],2.7,seam,back)
        cy((0,d*91,567),8,93,ss,back,2)
        cy((0,d*91,552),16,12,bk,back,2)
    softly((0,0,647),(146,303,142),wool,back,54,(0,-.22,0))
    softly((-49,0,648),(63,246,103),tweed,back,30,(0,-.22,0))
    if front:
        softly((78,0,196),(16,420,231),wool,back,7)
        pipe([(87,-205,309),(89,0,288),(87,205,309)],3.5,seam,back)
        side=1 if y<0 else -1
        box((107,side*274,507),(49,34,108),bk,unit,6,(0,-.21,0))
        box((97,side*274,561),(29,24,9),red,unit,3)
for d in [-1,1]:
    seat(1073,401*d)
    seat(1964,436*d,False)
    box((1314,d*466,306),(1783,559,29),carpet,bv=12)
    for x in [848,1709]:
        box((x,d*456,325),(500,440,11),vinyl,bv=5)
        for j in range(15):box((x,d*456-170+j*24,331),(451,8,5),satin,bv=2)
    pipe([(1497,d*720,314),(1519,d*712,1164),(1453,685*d,1043),(1185,d*656,546)],10,vinyl)
    box((1522,717*d,1153),(63,37,43),rub,bv=12)
softly((1973,0,467),(465,517,133),wool,bv=44)
softly((2252,0,743),(116,468,562),tweed,bv=33,rot=(0,.26,0))
softly((2417,0,913),(614,1390,49),carpet,bv=18)
for d in [-1,1]:
    cy((2506,d*435,939),87,13,satin,None,2,0,4)
    for j in range(9):
        cy((2506,d*435,946),16+j*8,3,zinc,None,2,14+j*8,.5)
    # door cards with manual window winders
    for x,wid in [(1027,1036),(1970,759)]:
        softly((x,d*777,600),(wid,56,504),vinyl,bv=23)
        softly((x,d*740,603),(wid-40,26,346),wool,bv=10)
        box((x,d*718,732),(wid-56,9,36),wood,bv=4)
        box((x,d*716,752),(wid-54,5,4),ss,bv=2)
        softly((x+28,d*695,583),(492,99,62),vinyl,bv=24)
        pipe([(x-110,d*692,594),(x-154,d*680,645),(x-251,d*732,667)],20,vinyl)
        box((x-63,d*708,692),(142,43,44),satin,bv=9)
        box((x-56,d*684,696),(104,19,17),ss,bv=6)
        box((x+178,d*706,795),(61,53,11),bk,bv=4)
        cy((x+178,d*697,825),8,58,ss,None,2)
        cy((x+178,d*697,852),11,28,bk,None,2)
        cy((x+204,d*711,514),26,47,bk,None,1)
        link((x+204,d*690,514),(x+308,d*690,482),12,ss)
        cy((x+308,d*667,482),17,46,bk,None,1)
        box((x,d*756,853),(wid-9,62,24),vinyl,bv=10)
# dash and controls
group('71 • Dash',body)
softly((559,0,765),(317,1480,141),vinyl,bv=49)
softly((633,0,652),(164,1468,167),leather,bv=35)
box((719,0,746),(21,1457,92),wood,bv=8)
for i in range(2):box((730,0,705+i*83),(7,1457,3),bright,bv=1)
softly((718,387,625),(33,540,132),vinyl,bv=15)
box((738,387,652),(16,109,31),bk,bv=6)
cy((749,387,652),10,9,ss)
for y,w0 in [(-652,119),(-62,134),(93,134),(639,123)]:
    box((742,y,755),(34,w0,78),bk,bv=9)
    for h in range(7):box((762,y,725+h*10),(12,w0-14,4),zinc,bv=1)
    box((770,y,758),(14,29,8),al,bv=2)
cluster=pivot('Binnacle',(715,-389,827))
cluster.rotation_euler.y=-.23
softly((-20,0,0),(189,452,202),satin,cluster,35)
softly((71,0,0),(32,423,172),ink,cluster,14)
box((81,0,92),(102,431,17),vinyl,cluster,8)
for j,(yy,r,cap) in enumerate([(-84,71,8),(84,71,200),(-176,24,1),(176,24,1)]):
    cy((90,yy,0),r+6,11,fe,cluster,0,r+2)
    cy((95,yy,0),r+2,6,ss,cluster,0,r)
    cy((94,yy,0),r,6,ink,cluster)
    for i in range(41 if j<2 else 11):
        t=i/(40 if j<2 else 10);a=pi*1.25-1.5*pi*t
        box(circ((98,yy,0),0,r-6,a),(2,11 if i%5==0 else 5,2),mark if t>.8 and j==0 else iv,cluster,.25,(a,0,0))
        if i%5==0 and j<2:
            writing(str(round(cap*t)),circ((100,yy,0),0,r-20,a),10,iv,cluster)
    if j<2:
        writing(['x1000','km/h'][j],(100,yy,-27),9,iv,cluster)
        writing(['1 9 8 2','0 1 4 5 7 2'][j],(100,yy,23),8,glow,cluster)
    dial=pivot('Speedometer' if j==1 else 'Telltale',(102,yy,0),cluster)
    if j<2:rot(dial,0,lambda q:pi*1.25-pi*1.5*(q['rpm']/8000 if j==0 else abs(q['wheel'])*.3*TAU*.06/200))
    else:dial.rotation_euler.x=pi*.38
    box((0,(r-12)*.5,0),(2,r-6,3),red,dial,.8)
    cy((1,0,0),6,4,bk,dial)
softly((666,0,568),(190,308,347),vinyl,bv=25)
console=pivot('Controls',(776,0,607))
console.rotation_euler.y=-.18
for z in [25,-21,-68]:
    box((0,0,z),(28,239,40),satin,console,4)
    for d in [-1,1]:
        cy((22,102*d,z),15,24,fe,console)
        box((36,102*d,z+10),(2,3,8),iv,console,.4)
    if z==25:
        box((16,0,z),(7,145,24),ink,console,2)
        writing('FM   98.4',(21,0,z),16,lcd,console)
    else:
        for i in range(7):box((21,-64+i*22,z),(17,19,15),zinc,console,3)
for i in range(5):box((789,-101+i*51,683),(24,37,26),red if i==2 else satin,bv=6)
softly((1189,0,448),(741,295,85),vinyl,bv=23)
for i in range(5):
    box((980,0,504+i*15),(170-22*i,167-16*i,18),rub,bv=8)
softly((1347,0,535),(312,237,111),leather,bv=35)
pipe([(1300,-133,499),(1224,-132,531),(1063,-133,567)],16,satin)
link((1159,-133,547),(1060,-133,568),18,rub)
# steering and pedals
group('72 • Steering & pedals',frame)
column=pivot('Column',(994,-392,866));column.rotation_euler.y=-.41
cy((-179,0,0),36,384,vinyl,column)
cy((-109,0,0),56,147,vinyl,column)
handwheel=axis('Steering wheel',(0,0,0),0,lambda q:-(q['steerl']+q['steerr'])*7.25,column)
pipe([pt(0,0,174,TAU*j/112) for j in range(112)],16,leather,handwheel,'Wheel rim',True,False)
for a in [0,pi,-pi*.5]:
    box(circ((-16,0,0),0,103,a),(33,147,36),vinyl,handwheel,10,(a,0,0))
    box(circ((2,0,0),0,100,a),(6,104,13),zinc,handwheel,3,(a,0,0))
softly((0,0,0),(88,178,88),vinyl,handwheel,33)
cy((46,0,0),25,8,ss,handwheel)
cy((51,0,0),22,3,paint,handwheel)
writing('14',(54,0,0),22,iv,handwheel)
for d in [-1,1]:
    link((-107,19*d,16),(-62,175*d,63),6,fe,column)
    cy((-62,173*d,63),12,49,rub,column,1)
for i,y in enumerate([-525,-397,-267]):
    p=pivot(['Clutch pedal','Brake','Throttle'][i],(506,y,648))
    rot(p,1,lambda q:-.4+.32*(q['clutch'] if i==0 else pulse(478,490,540,560,q['frame']) if i==1 else (q['rpm']-850)/1400))
    box((0,0,-100),(12,13,201),fe,p,3)
    box((0,0,-211),(20,76 if i<2 else 42,67 if i<2 else 105),rub,p,6)
    for j in range(6):box((11,0,-233+j*8),(4,62 if i<2 else 38,4),bk,p,1)
link((699,-393,728),(289,-363,353),16,fe)
link((289,-363,353),(156,-341,253),18,ss)
group('73 • Interior brightwork',body)
link((976,0,1300),(928,0,1199),11,satin)
softly((915,0,1191),(55,248,79),rub,bv=17)
box((944,0,1191),(6,222,63),bright,bv=3)
for d in [-1,1]:
    box((1104,367*d,1305),(188,486,31),wool,bv=15,rot=(0,-.12,0))
    pipe([(1309,643*d,1284),(1331,611*d,1252),(1465,611*d,1252),(1485,642*d,1284)],9,tweed)
    pipe([(1839,643*d,1284),(1861,611*d,1252),(1995,611*d,1252),(2015,642*d,1284)],9,tweed)

