"""Light optics, shut faces, bumpers, end panels and trim."""
reflect=mat('Silver reflector',(.69,.72,.73),.91,.152)
tangerine=mat('Amber lens',(.98,.223,.013),.38,.22)
ruby=mat('Tail glass',(.26,.004,.004),.28,.19)
lamp=glassmat('Pressed lens',(.951,.958,.924),.055,.144)
warm=mat('Warm bulb',(.965,.82,.55),.25,.2)
def badge(x,y,z,r,sign=-1):
    cy((x,y,z),r,9,ss,None,0,0,2,80)
    cy((x+sign*5,y,z),r-3,3,paint,None,0,0,1)
    label('14',(x+sign*7,y,z),r,iv,(pi/2,0,sign*pi/2))
group('65 • Nose and optics',body)
# fascia
box((-782,0,533),(116,1608,392),paint,bv=36)
box((-777,0,713),(83,1590,198),bk,bv=19)
box((-763,0,790),(133,1575,53),paint,bv=19)
box((-777,0,541),(139,1616,62),paint,bv=13)
for d in [-1,1]:
    box((-736,d*763,635),(158,112,333),paint,bv=32)
    box((-717,d*776,432),(207,91,207),paint,bv=28)
    y=d*556
    box((-820,y,680),(46,344,215),satin,bv=19)
    box((-842,y,680),(21,329,202),bright,bv=10)
    box((-851,y,680),(11,318,192),bk,bv=5)
    for side,length,offset in [(d,175,63),(-d,114,92)]:
        hy=y+side*offset
        box((-856,hy,680),(14,length+4,180),zinc,bv=6)
        box((-862,hy,680),(8,length-2,173),fe,bv=3)
        for j in range(6):
            box((-867,hy,610+j*28),(6,length-9,20),reflect,bv=2,rot=(.0,.16*(j-2.5),0))
        cy((-873,hy,679),min(46,length*.32),12,ss,None,0,0,4)
        cy((-880,hy,680),17,9,warm,None,0,0,4)
        box((-888,hy,680),(10,length,173),lamp,bv=5)
        for j in range(int(length/7)):
            box((-895,hy+7*j-length/2+4,680),(3.3,1.8,168),reflect,bv=.8)
        for z in [647,714]:box((-897,hy,z),(2,length,2),bright,bv=.95)
    box((-792,d*779,680),(108,124,209),satin,bv=13)
    box((-782,d*835,680),(112,18,197),satin,bv=7)
    for j in range(14):
        z=592+j*13.3
        box((-850,d*782,z),(21,120,13),tangerine,bv=3.7)
        box((-782,d*843,z),(103,14,12),tangerine,bv=3.7)
    for j in range(6):box((-862,d*(737+j*18),680),(4,3,182),br,bv=1)
box((-834,0,682),(40,774,218),bright,bv=16)
box((-846,0,682),(34,760,206),satin,bv=13)
box((-864,0,682),(9,744,188),bk,bv=4)
for y in range(-330,350,55):box((-874,y,682),(8,4,183),satin,bv=1.8)
for j in range(11):
    box((-878,0,598+j*16.4),(20,739,8),framepaint,bv=3,rot=(0,-.26,0))
    box((-888,0,601+j*16.4),(4,737,2.4),zinc,bv=1)
badge(-895,0,680,40)
for i in [-1,1]:
    box((-840,514*i,403),(39,211,82),bk,bv=9)
    box((-861,514*i,403),(14,194,63),reflect,bv=6)
    for j in range(23):box((-871,514*i-88+j*8,403),(5,7,59),lamp,bv=2)
box((-825,0,391),(32,737,106),satin,bv=11)
for j in range(5):box((-844,0,353+18*j),(11,720,6),zinc,bv=2)
box((-758,0,324),(164,1571,65),paint,bv=23)
box((-760,0,295),(182,1517,33),satin,bv=13)
group('66 • Tail lamps',body)
box((3407,0,618),(104,1602,543),paint,bv=31)
box((3378,0,827),(143,1581,71),paint,bv=19)
box((3465,0,647),(22,1523,220),satin,bv=9)
for d in [-1,1]:
    box((3407,d*755,602),(97,126,514),paint,bv=24)
    box((3475,d*529,651),(37,525,213),rub,bv=13)
    for j in range(4):
        for iz in range(2):
            m=[ruby,ruby,ruby,tangerine][j] if iz else [reflect,ruby,ruby,ruby][j]
            box((3494,d*(349+j*125),603+iz*97),(24,121,90),m,bv=8)
            for i in range(6):box((3507,d*(349+j*125),565+iz*97+i*15),(4,116,4),m,bv=1.8)
    for i in range(12):box((3410,d*845,565+i*15),(104,12,13),ruby if i<6 else tangerine,bv=3)
badge(3465,0,821,29,1)
label('F O U R T E E N',(3462,-515,812),39,ss,(pi/2,0,pi/2))
label('2.0  S',(3462,633,812),49,ss,(pi/2,0,pi/2))
group('67 • Bumpers',body)
for sign,x in [(-1,-883),(1,3514)]:
    box((x,0,507),(149,1751,124),rub,bv=33)
    box((x+sign*4,0,545),(146,1749,17),bright,bv=8.3)
    box((x+sign*12,0,482),(134,1726,10),satin,bv=4)
    for d in [-1,1]:
        box((x-147*sign,827*d,506),(340,108,122),rub,bv=25)
        box((x-154*sign,828*d,545),(333,109,16),bright,bv=7.6)
        box((x-55*sign,d*610,488),(170,72,79),fe,bv=11)
    px=x+79*sign if sign<0 else 3501
    pz=499 if sign<0 else 650
    box((px,0,pz),(18,454,124),satin,bv=7)
    box((px+sign*9,0,pz),(6,438,112),iv,bv=3)
    label('FR   14  •  82',(px+sign*14,0,pz),79,bk,(pi/2,0,sign*pi/2))
    for d in [-1,1]:bolt((px+sign*12,d*202,pz),None,0,6,fe,sign)

