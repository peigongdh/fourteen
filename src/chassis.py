"""Running gear, unibody floor, cooling, fuel, intake and exhaust."""
oxide=mat('Heat tint',(.24,.155,.097),.77,.34,True)
zinc=mat('Zinc',(.22,.24,.27),.72,.42,True)
framepaint=mat('Subframes',(.021,.032,.037),.44,.34,True)
satin=mat('Bonded trim',(.009,.013,.018),.27,.32,True)
paint=mat('Fjord green / base coat',(.0054,.046,.058),.68,.263,True)
paintBS=paint.node_tree.nodes.get('Principled BSDF')
paintBS.inputs['Coat Weight'].default_value=.46
paintBS.inputs['Coat Roughness'].default_value=.118
springred=mat('Ochre',(.7,.2,.019),.2,.38)
def framebox(a,z,width,height,thick,m):
    box((a,0,z),(thick,width,height),m,bv=min(thick/4,9))
group('50 • Front suspension',frame)
framebox(-186,160,1070,59,82,framepaint)
framebox(212,201,990,51,64,framepaint)
for d,k in [(-1,'l'),(1,'r')]:
    # Strut tower and fixed lower arm journals
    for x in [-269,214]:
        box((x,419*d,202),(79,111,84),framepaint,bv=10)
        cy((x,d*388,215),25,92,fe,None,1)
        cy((x,d*388,215),13,105,ss,None,1)
    box((-26,432*d,210),(584,74,53),framepaint,bv=12)
    pipe([(-75,d*434,180),(-95,340*d,244),(-102,211*d,296),(-105,118*d,296)],25,framepaint)
    cy((-103,d*195,288),40,40,rub,None,2)
    box((-103,d*130,310),(84,115,24),fe,bv=4)
    arm=pivot('Lower wishbone '+k,(0,d*385,197))
    rot(arm,0,lambda q:d*asin(q['frontlift']/223))
    for x in [-265,212]:
        link((x,0,0),(0,223*d,0),19,fe,arm)
        cy((x,0,0),31,47,framepaint,arm,0)
        cy((x,0,0),18,51,ss,arm,0)
    sheet('Pressed triangle',[(-185,60*d,5),(141,60*d,5),(0,224*d,5)],framepaint,14,arm,4)
    cy((0,d*223,0),28,27,al,arm,2)
    bolt((0,d*223,-17),arm,2,16,ss,-1)
    top=(0,514*d,714)
    cy(top,78,26,paint,None,2)
    cy((0,514*d,732),50,13,rub,None,2)
    cy((0,514*d,743),26,14,ss,None,2)
    bolts((0,d*514,728),None,2,64,3,9)
    bolt((0,d*514,751),None,2,13)
    leg=pivot('Damper '+k,top)
    rot(leg,0,lambda q:d*atan2(93,450-q['frontlift']))
    cy((0,0,-155),12,329,ss,leg,2)
    low=move(pivot('Spring perch '+k,p=leg),2,lambda q:-hypot(93,450-q['frontlift']))
    cy((0,0,107),27,250,fe,low,2)
    cy((0,0,208),33,21,ss,low,2)
    cy((0,0,162),72,13,fe,low,2)
    cy((0,0,-35),26,73,fe,low,2)
    sc=pivot('Spring '+k,p=leg)
    animate(sc,'scale',2,lambda q:(hypot(93,450-q['frontlift'])-176)/283)
    spring((0,0,-287),58,7.3,277,6,springred,sc)
    for j in range(9):cy((0,0,-120-j*11),23,8,rub,leg,2)
    h=hubs['f'+k]
    box((0,-d*118,-32),(45,34,143),fe,h,9)
    for z in [-73,-27,23]:
        cy((0,-d*118,z),15,69,ss,h,0)
        bolt((35,-d*118,z),h,0,11)
    link((0,-d*118,-56),(129,-d*144,-39),13,fe,h)
    cy((131,-d*143,-44),21,32,br,h,2)
    steering=move(pivot('Rack tie '+k,(150,419*d,252)),1,lambda q:d*420+128*sin(q['steer'+k]))
    def tie_delta(q):
        a=q['steer'+k]
        return (131*cos(a)+d*143*sin(a)-150,131*sin(a)+d*(305-143*cos(a))-128*sin(a),4+q['frontlift'])
    tie=pivot('Track rod '+k,p=steering)
    rot(tie,2,lambda q:atan2(tie_delta(q)[1],tie_delta(q)[0]))
    joint_rod=pivot('Ball and socket '+k,p=tie)
    rot(joint_rod,1,lambda q:-atan2(tie_delta(q)[2],hypot(*tie_delta(q)[:2])))
    animate(joint_rod,'scale',0,lambda q:hypot(*tie_delta(q))/160.)
    cy((80,0,0),10,160,ss,joint_rod)
    for j in range(9):cy((0,d*j*10,0),31-j*1.3,7,rub,steering,1)
    pipe([(126,d*440,393),(55,d*496,506),(12,610*d,426),(81,d*660,330)],4.7,rub)
cy((155,0,251),28,870,fe,None,1)
for i in range(-9,10):cy((155,39*i,251),30,8,bk,None,1)
pipe([(127,510,250),(90,548,161),(-193,547,167),(-232,412,163),(-231,-395,163),(-194,-548,167),(34,-543,159),(127,-510,261)],12,bl)
group('51 • Rear trailing links',frame)
for d,k in [(-1,'l'),(1,'r')]:
    for upper in [0,1]:
        x,y,z=(1960,524*d,237) if not upper else (2200,298*d,355)
        obj1=pivot('Trailing arm '+k,(x,y,z))
        rot(obj1,1,lambda q:-atan2(q['rearlift'],P.wheelbase-x))
        long=P.wheelbase-x
        box((long/2,0,0),(long,58 if not upper else 43,39),fe,obj1,8)
        for dx in [0,long]:
            cy((dx,0,0),32,78,framepaint,obj1,1)
            cy((dx,0,0),19,84,al,obj1,1)
            bolt((dx,42*d,0),obj1,1,11,ss,d)
        box((x,y,z+50),(103,88,89),framepaint,bv=11)
        box((0,y,z-300),(75,62,103),fe,rear,9)
    springbase=pivot('Live axle spring '+k,(-41,478*d,63),rear)
    animate(springbase,'scale',2,lambda q:1-q['rearlift']/254)
    spring((0,0,0),65,9,254,7,springred,springbase)
    cy((-41,478*d,58),82,21,fe,rear,2)
    cy((2599,478*d,623),86,29,framepaint,None,2)
    cy((38,d*536,14),26,68,fe,rear,1)
    leg=pivot('Rear shock '+k,(2760,d*536,625))
    rot(leg,1,lambda q:atan2(82,311-q['rearlift']))
    cy((0,0,-145),9,292,ss,leg,2)
    lower=move(pivot('Shock shell',p=leg),2,lambda q:-hypot(82,311-q['rearlift']))
    cy((0,0,87),22,191,al,lower,2)
    for j in range(5):cy((0,0,152+j*9),25,5,bk,lower,2)
    cy((0,0,80),23,55,red,lower,2)
link((2736,-483,285),(2742,460,338),13,fe)
for d in [-1,1]:
    box((2738,d*471,321),(40,38,139),framepaint,bv=5)
    cy((2736,d*470,329),29,45,al)
group('52 • Structural floor',frame)
# floor stampings and raised tunnel
for d in [-1,1]:
    box((1320,d*483,278),(1780,618,26),framepaint,bv=11)
    box((1325,775*d,294),(1935,99,142),paint,bv=14)
    box((1307,d*798,225),(1860,13,43),fe,bv=4)
    for j in range(5):
        box((1285,(282+j*91)*d,261),(1550,32,18),bk,bv=8)
    for x in [544,817,1240,1660,2020]:
        box((x,d*488,246),(80,604,44),fe,bv=7)
        for y in [229,405,593,721]:bolt((x,d*y,222),None,2,8,ss,-1)
    for x1,x2,z in [(-752,463,342),(2090,2385,409),(2349,2981,643),(2940,3400,510)]:
        box(((x1+x2)*.5,d*416,z),(x2-x1,82,102),framepaint,bv=14)
    for x1,z1,x2,z2 in [(2150,390,2372,642),(2938,644,3053,510),(-120,346,-50,208)]:
        link((x1,416*d,z1),(x2,416*d,z2),44,framepaint)
    box((383,465*d,596),(39,584,498),paint,bv=12)
    box((252,d*508,485),(401,95,212),framepaint,bv=9)
    cy((0,d*514,616),104,202,paint,None,2,89,6)
    box((-614,d*554,557),(319,224,25),paint,bv=7)
    # moving inner liners clear tyres
    for x in [0,P.wheelbase]:
        turn((x,716*d,300),[(-147,365),(116,365),(116,355),(-147,355)],rub,None,1,3,72,'Inner wheel tub',(-1.72,1.72))
box((1290,0,459),(1870,380,16),framepaint,bv=6)
for d in [-1,1]:
    box((1310,d*181,362),(1825,14,178),framepaint,bv=6)
box((2426,0,663),(910,1132,36),framepaint,bv=13)
box((3143,0,537),(662,1353,48),framepaint,bv=12)
framebox(3342,455,1440,95,77,fe)
framebox(-739,372,1450,94,71,fe)
framebox(381,694,1550,269,63,paint)
framebox(666,228,999,47,74,fe)
box((614,0,231),(135,164,34),rub,bv=9)
group('53 • Fuel, brake & exhaust',frame)
box((3107,199,389),(463,832,181),fe,bv=47)
for y in [-91,454]:
    box((3104,y,296),(443,33,7),zinc,bv=3)
    for x in [2879,3335]:box((x,y,369),(8,33,169),zinc,bv=3)
pipe([(3288,454,417),(3312,742,508),(3165,817,671)],27,fe)
for j in range(4):
    y=216+14*j
    pipe([(2970,y,353),(2750,y,502),(2445,y,489),(2206,y,333),(1989,y,209),(781,y,208),(472,y,237),(314,y,498)],3.4,br if j==0 else zinc)
    for x in [750,1070,1514,1823,2063]:
        box((x,y,207),(13,14,9),bk,bv=1)
pipe([(141,-248,257),(352,-241,211),(761,-312,180),(1722,-305,178),(2107,-261,197),(2456,-190,386),(2621,-194,469),(2780,-239,422),(2909,-354,246),(3266,-421,244),(3544,-425,259)],24,oxide)
for x,y,z,r,l in [(672,-296,181,57,280),(1505,-305,178,60,448),(3083,-382,243,81,391)]:
    cy((x,y,z),r,l,zinc,None,0,0,8,64)
    for a in [-1,1]:
        cy((x+a*(l/2-19),y,z),r+3,8,ss,None,0,r-3,2)
        box((x+a*(l/2-41),y,z+r+31),(25,12,79),fe,bv=3)
cy((3500,-425,259),32,163,ss,None,0,28,1.3)
cy((3547,-425,259),28,11,bk)
group('54 • Engine services',engine)
for i in range(4):
    x=i*102
    pipe([(x+19,-74,261),(x+24,-146,235),(103+x*.58,-186,99),(230+x*.34,-210,27),(375,-248,-83)],19,oxide)
    cy((x+19,-97,261),25,12,fe,None,1)
    pipe([(x-19,80,266),(x,151,257),(105+x*.3,186,216),(153,196,233)],18,al)
    box((x-19,95,266),(59,12,49),al,bv=5)
    for side in [-1,1]:bolt((x-19+side*21,105,281),None,1,5)
cy((371,-247,-83),38,53,oxide)
for z,r,width,m in [(246,60,39,al),(274,48,16,fe),(307,67,53,al),(341,69,8,br),(354,43,22,bk),(372,135,17,fe),(395,130,43,framepaint),(420,137,12,bk),(427,93,4,fe)]:
    cy((153,206,z),r,width,m,None,2,0,3)
bolt((153,206,431),None,2,9)
for a in [0,pi/2,pi,pi*1.5]:
    box((153+134*cos(a),206+134*sin(a),398),(11,24,47),ss,None,2,(0,0,a))
pipe([(64,260,390),(-50,291,382),(-203,282,322),(-290,337,310)],38,rub)
for x in range(-194,-54,10):cy((x,287,348+.39*(x+140)),41,5,bk,None,0,34)
for x,y,z,r,m in [(211,-111,31,42,red),(302,107,50,48,fe),(-23,-157,63,62,al),(-12,114,112,51,fe)]:
    cy((x,y,z),r,113,m,None,0,0,6)
    for dx in [-40,-32,36]:cy((x+dx,y,z),r+3,6,zinc)
    cy((x-69,y,z),r*.47,38,bk)
    bolts((x-89,y,z),None,0,r*.31,4,4,-1)
for y,z,r in [(-157,63,34),(114,112,31),(0,156,34)]:
    cy((-87,y,z),r,19,fe)
    cy((-97,y,z),r-4,7,ss)
    bolt((-103,y,z),None,0,10,al,-1)
pipe([(-88,-30,-33),(-88,-180,34),(-88,-189,72),(-88,-26,183),(-88,9,189),(-88,143,132),(-88,141,92),(-88,36,-25)],6,rub,closed=True)
cy((-48,107,219),34,66,bk,None,2)
group('55 • Cooling & battery',frame)
box((-632,0,534),(62,708,393),bk,bv=16)
for z in [339,727]:box((-632,0,z),(84,749,45),framepaint,bv=11)
for d in [-1,1]:
    box((-632,359*d,530),(78,53,410),fe,bv=9)
    for i in range(68):
        box((-632+d*32,0,357+i*5),(3,665,1.5),zinc,bv=.4)
for i in range(29):box((-598,-317+i*22.5,528),(6,6,353),fe,bv=1.7)
cy((-584,0,544),165,28,fe,None,0,152,5)
cy((-574,0,544),32,65,bk)
for i in range(7):
    a=i*TAU/7
    box(circ((-584,0,544),0,87,a),(18,122,32),rub,None,6,(a,0,.16))
for path in [[(-621,-242,719),(-489,-252,710),(-400,-202,653),(-267,-91,537)],[(-624,235,380),(-505,246,371),(-371,196,387),(-285,105,432)]]:
    pipe(path,17,rub)
    for p0 in path[0:2]:cy(p0,20,12,ss,None,0,15)
cy((-631,258,762),25,23,ss,None,2)
box((-522,-527,573),(201,211,219),bk,bv=10)
box((-522,-527,682),(206,222,24),rub,bv=7)
for j in range(6):cy((-598+j*30,-550,699),11,10,rub,None,2)
for d in [-1,1]:
    cy((-522+d*69,-456,703),13,24,ss,None,2)
    pipe([(-522+d*69,-456,703),(-503+d*78,-390,682),(-385,-341,464+d*16),(-208,-149,396+d*15)],6,red if d>0 else rub)
box((-522,-521,698),(24,211,8),zinc,bv=3)
box((-505,556,602),(172,185,191),iv,bv=28)
cy((-503,559,703),31,22,bl,None,2)
cy((284,-348,610),91,75,bk)
cy((204,-348,610),27,101,ss)
box((206,-348,667),(93,61,55),iv,bv=10)
cy((206,-348,701),23,17,yw,None,2)
for i in range(4):
    pipe([(164,-357+12*i,610),(122,-357+12*i,603),(126,-323+13*i,433),(246,-274+12*i,356),(311,-222+12*i,232)],3.1,br)
for d in [-1,1]:
    pipe([(-539,405*d,682),(-330,355*d,648),(-87,315*d,602),(174,260*d,499),(357,215*d,521)],7.7,bk)


# service markings, fuel line, coil and cap distribution
group('56 • Service access',frame)
box((-518,-511,696),(117,43,2),bl,bv=.7)
label('12 V    55 Ah',(-520,-506,697.4),13,iv)
for d in [-1,1]:
    label('+' if d>0 else '−',(-522+69*d,-480,695),17,red if d>0 else iv)
    link((-696,411*d,649),(-568,344*d,617),9,fe)
    box((-621,378*d,628),(32,23,39),fe,bv=5)
    bolt((-624,d*379,647),None,2,7)
    for j in range(7):
        x=326-j*24
        box((x,d*299,664),(12,65,83),satin,bv=4)
        bolt((x,d*301,709),None,2,4)
    for x in [283,139,-158,-349]:
        box((x,d*651,690),(87,48,22),paint,bv=7)
        bolt((x,d*651,702),None,2,8)
    box((-89,d*686,692),(930,40,18),paint,bv=5)
    box((-51,d*643,675),(728,29,17),rub,bv=5)
    for j in range(12):
        x=-443+j*68
        bolt((x,d*689,702),None,2,5,zinc)
# Fluid bottle, firewall couplings, serial & warning plates
for x,y,z,r,m in [(-504,558,713,17,iv),(-627,258,775,19,yw),(208,-348,708,15,iv)]:
    cy((x,y,z),r,2,m,None,2)
    label('!',(x,y,z+1.5),18,bk)
box((-635,-105,751),(49,162,4),iv,bv=1)
label('CAUTION',(-636,-108,754),21,bk,(0,0,-pi/2))
box((-639,126,751),(49,177,4),fe,bv=1)
label('14   /   FR 20',(-638,126,754),18,iv,(0,0,-pi/2))
for y in range(-245,246,49):
    cy((340,y,737),18,23,rub)
    cy((320,y,737),12,25,br)
    pipe([(312,y,737),(285,y,717),(257,y+13,632),(255,y+22,550)],6,bk)
for i in range(4):
    pipe([(345,129+i*13,675),(247,144+16*i,684),(158,167+10*i,521),(98,156+17*i,509)],4.2,oxide)
for d in [-1,1]:
    # front subframe rail caps
    box((1112,d*442,303),(1167,42,18),framepaint,bv=6)
    for j in range(5):
        box((1227,(244+j*93)*d,301),(1189,41,17),fe,bv=7)
    for x in [767,1227,1637]:
        box((x,d*460,307),(79,479,21),zinc,bv=6)
        for y in [258,423,651]:bolt((x,d*y,318),None,2,8)
    for j in range(7):
        box((2600,(66+72*j)*d,682),(602,30,16),framepaint,bv=6)
    for j in range(12):
        bolt((2630+42*j,d*472,681),None,2,6,ss)
    # retainers and rear shock tower caps
    box((2654,526*d,632),(186,120,42),framepaint,bv=7)
    cy((2760,d*536,663),46,57,fe,None,2)
    bolt((2760,d*536,692),None,2,13)
group('57 • Induction trim',engine)
for j in range(49):
    a=j*TAU/49
    box(circ((153,206,396),2,131,a),(4,6,32),fe,None,.8,(0,0,a))
cy((153,206,430),82,3,bl,None,2)
label('SOHC',(153,174,432),25,iv,(0,0,-pi/2))
label('2.0 L',(153,244,432),21,iv,(0,0,-pi/2))
for i in range(11):
    cy((153,206,428),99+i*2.7,2.5,zinc,None,2,98+i*2.7,.4,80)
for d in [-1,1]:
    for j in range(8):
        x=-18+46*j
        bolt((x,72*d,401),None,2,4,ss)
for y in [-40,-7,23,57]:
    bolt((371,y,369),None,0,6,ss)
cy((-46,109,215),35,60,oxide,None,2)
for i in range(4):
    cy((-46,102+9*i,243),6,22,fe,None,2)
pipe([(-46,109,246),(-77,130,300),(-22,267,258),(151,258,291)],4.8,rub)
pipe([(327,112,205),(295,144,247),(266,169,264),(222,188,285)],6,br)
for y in [-135,171]:
    pipe([(263,y,69),(257,y,142),(267,y*1.33,128),(247,y*1.53,41)],4.5,br)

