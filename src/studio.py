rig=b.data.objects.new('Light stand',None);shop.objects.link(rig)
group('Studio',rig,shop)
def fixture(name,pos,target,size,power,color):
    light(name,pos,target,size,power,color)
    return b.data.objects[name]
groundmat=mat('Stage floor',(.049,.056,.065),.19,.35,True)
box((0,0,-53),(180000,180000,106),groundmat,bv=0)
fixture('Sweep',(535,-350,4230),(1100,0,300),(6150,830),258,(1,.946,.85))
fixture('Roof trace',(1820,2250,2887),(1300,0,620),(5710,336),243,(.81,.927,1))
fixture('Side stripe',(1760,-3740,1673),(1150,0,712),(5800,151),123,(.79,.92,1))
fixture('Front reveal',(-2480,1877,1607),(-200,0,629),(1083,2526),172,(1,.90,.77))
fixture('Tail edge',(4810,-720,1439),(2740,0,535),(747,2911),257,(1,.84,.61))
fixture('Eye',(-2701,-3104,1360),(580,0,440),(823,2490),107,(.89,.94,1))
s.camera=cam('A | Fourteen',(-5100,-7212,1840),(1110,0,693),5600)
s.camera.data.type='PERSP';s.camera.data.lens=62
s.view_settings.exposure=-.39
s.render.resolution_x=3840;s.render.resolution_y=2160


# Seamless cyclorama, neutral gunmetal and two continuous tungsten reveals
wallmat=mat('Acoustic graphite',(.029,.036,.045),.16,.49)
strip=mat('Wall wash',(1,.6,.26),.1,.26)
bs=strip.node_tree.nodes.get('Principled BSDF')
bs.inputs['Emission Color'].default_value=(1,.53,.2,1);bs.inputs['Emission Strength'].default_value=4.1
theta=-.683
def studio_pt(x,y,z):return (1150+x*cos(theta)-y*sin(theta),y*cos(theta)+x*sin(theta),z)
q=[]
for x in [-16000,16000]:
    q.append([studio_pt(x,4350+1530*sin(a*pi/2),1530*(1-cos(a*pi/2))-.7) for a in marks(0,1,36)]+[studio_pt(x,5880,12000)])
surface('Cyclorama',q,wallmat)
for d in [1,-1]:
    x=2450*d
    box(studio_pt(x,5842,1750),(5740,68,61),bk,bv=5,rot=(0,0,theta))
    box(studio_pt(x,5805,1750),(5740,11,16),strip,bv=4,rot=(0,0,theta))
for x in [-6200,-4660,-3120,3120,4660,6200]:
    box(studio_pt(x,5852,2750),(15,62,2790),framepaint,bv=6,rot=(0,0,theta))
fixture('Back glow',studio_pt(0,3955,3160),studio_pt(0,5580,993),(6050,600),133,(.58,.77,1))

