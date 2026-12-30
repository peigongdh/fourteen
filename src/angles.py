STILLS.update(Front=0,Flank=0,Rear=0,Driveway=435,Open=0,Structure=3,Base=0,Interior=269,Knuckle=667,Parts=797,Wheel=2,Detail=1,Rolling=451,Plan=2,BackView=609,Start=368,Entry=410,End=538,Exit=500,Sweep=453)
FILMS.update(Bend=(368,171),Explode=(736,128),Ride=(650,84),Orbit=(0,120),Back=(569,75))
def exterior(key,u,f):
    if key=='BackView':key='Back'
    if key in ('Start','Entry','End','Exit','Sweep'):
        u={'Start':0,'Entry':.25,'End':1.,'Exit':.78,'Sweep':.5}[key]
        key='Bend'
    # Rotate the lighting stage for the rear photograph, keeping the car on its datums.
    rig=objects['Light stand']
    rig.rotation_euler.z=pi if key=='Rear' else 0
    rig.location.x=2.30 if key=='Rear' else 0
    v=ease(u)
    road=key in ('Bend','Driveway','Rolling','Back')
    for c in shop.children:
        c.hide_render=(c.name!='Test circuit') if road else c.name=='Test circuit'
        c.hide_viewport=c.hide_render
    sky=s.world.node_tree.nodes.get('Background')
    sky.inputs[1].default_value=1.65 if road else .43
    s.view_settings.exposure=-.58 if road else -.39
    show([])
    if key in ('Front','Rear','Flank','Orbit','Detail','Wheel'):
        if key=='Front':look(follow,(-5100,-7212,1840),(1110,0,680),0,62)
        if key=='Rear':
            look(follow,(6720,7050,2134),(1480,0,701),0,62)
        if key=='Flank':look(follow,(1250,-9780,1270),(1300,0,717),0,65)
        if key=='Detail':look(follow,(-2477,-1706,955),(-782,-424,632),0,57)
        if key=='Wheel':look(follow,(-834,-2344,695),(0,-740,330),0,62)
        if key=='Orbit':
            t=-2.68+2.32*v
            look(follow,(1310+9090*cos(t),9090*sin(t),1590+1450*sin(pi*u)),(1310-186*cos(t+pi),0,690),0,57)
    if key=='Open':
        show(['62'])
        look(follow,(-1990,-1478,3143),(-143,0,635),0,58)
    if key=='Interior':
        show(['70 • Upholstery'])
        look(follow,(1647,-165,1201),(766,-211,714),0,28)
    if key=='Structure':
        show(['6','70','71','73'])
        look(follow,(-3112,-6200,4715),(1270,0,369),0,60)
    if key in ('Base','Plan'):
        show(['6','70','71','73'])
        if key=='Base':
            for c in shop.children:c.hide_render=True
            s.world.node_tree.nodes.get('Background').inputs[1].default_value=1.63
            look(follow,(890,-1560,-5061),(1311,0,342),5480)
        else:look(follow,(1260,0,7207),(1260,0,299),5430)
    if key in ('Knuckle','Ride'):
        show(['6','7','45 • Tyre fl','45 • Tyre rl','52','54','55','53'])
        if key=='Knuckle':look(follow,(-960,-2184,858),(0,-465,403),0,49)
        else:
            off=2640*ease(max(0,min(1,(u-.37)/.20)))
            look(follow,(-913+off,-2895,971),(off,-477,389),0,42)
    if key in ('Parts','Explode'):
        look(follow,(-3302,-7174,3480),(1150,0,1419),6740)
    if road:
        if key=='Rolling':
            look(follow,(6022,2581,2105),(1520,0,693),0,34)
        elif key=='Back':
            look(follow,(5520,-4432,2134),(1450,0,630),0,38)
        else:
            look(follow,(-4646+2681*v,-4988,1915+1670*v),(1150,0,720),0,39 if key=='Bend' else 42)

