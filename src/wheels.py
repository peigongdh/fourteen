# 14 inch wheel and ribbed 600 mm tyre. Hollow vent ring with solid webs.
rim=mat('Champagne alloy',(.46,.455,.41),.77,.3,True)
sidewall=mat('Moulded sidewalls',(.024,.027,.03),.04,.54,True)
for code,w in wheels.items():
    d=-1 if code[1]=='l' else 1
    group('45 • Tyre '+code,w)
    profile=[(-90,184),(-96,197),(-99,225),(-94,258),(-83,279),(-74,288),(-60,292),(-43,294),(43,294),(60,292),(74,288),(83,279),(94,258),(99,225),(96,197),(90,184)]
    turn((0,0,0),profile,rub,None,1,2.9,144,'185 / 65 R14')
    for i in [-1,1]:
        cy((0,95*i,0),250,5,sidewall,None,1,202,2,144)
        for u,r in [(97,208),(98,212),(98,240),(97,247),(94,253),(91,259)]:
            cy((0,u*i,0),r,3,sidewall,None,1,r-1.9,.44,128)
    vs=[];fs=[]
    for lane in range(-2,3):
        for j in range(80):
            a=(j+.45*lane)*TAU/80
            center=lane*31
            k=len(vs)
            for height in [289,300]:
                for y0 in [-14,14]:
                    for u in [-.026,.026]:
                        yy=center+y0;radius=height-7*(yy/76)**4
                        vs.append(pt(1,yy,radius,a+u+y0*.00077*(1 if lane>0 else -1)))
            fs.extend([tuple(k+x for x in face) for face in [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)]])
    mesh('400 tread blocks',vs,fs,rub,bev=1.3)
    for y,r in [(0,300),(-31,299.7),(31,299.7)]:cy((0,y,0),r,10,rub,None,1,291,1.7,160)
    for a in [-1,1]:
        cy((0,85*a,0),191,9,ss,None,1,175,2.3,128)
        cy((0,73*a,0),183,19,rim,None,1,171,2.4,128)
    cy((0,0,0),176,147,rim,None,1,166,1.8,144)
    def dish(points,m):
        pr=[(d*y,r) for y,r in points]
        turn((0,0,0),pr if d>0 else pr[::-1],m,None,1,1.75,144)
    dish([(-17,91),(28,121),(57,130),(65,127),(60,121),(33,108),(-9,85),(-10,54),(-22,54)],rim)
    dish([(36,164),(65,171),(82,178),(89,172),(80,163),(64,157),(35,155)],rim)
    for j in range(14):
        a=j*TAU/14
        turn((0,0,0),[(37,164),(60,164),(60,121),(37,121)] if d>0 else [(-60,164),(-37,164),(-37,121),(-60,121)],rim,None,1,3,9,'Vent web',(a-.096,a+.096))
    cy((0,d*12,0),84,63,rim,None,1,0,3)
    bolts((0,d*46,0),None,1,61,5,12,d,pi/5)
    dish([(34,44),(57,46),(67,40),(69,0),(39,0)],ss)
    cy((0,69*d,0),32,3,bl,None,1,0,1.4)
    label('14',(0,71*d,0),28,iv,(pi/2,0,0 if d<0 else pi))
    for j in range(36):
        a=TAU*j/36
        box(circ((0,d*99,0),1,218,a),(2,1.5,7),sidewall,None,.25,(0,a,0))
    cy((0,84*d,163),5,21,bk,None,1)
    cy((0,96*d,163),5.6,7,ss,None,1)
    box((0,99*d,243),(10,1.8,12),yw,bv=.8)

