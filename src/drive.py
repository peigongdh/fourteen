"""Shared chassis geometry and explicit kinematics. MM, s, radians. +X aft, +Y right."""
from math import pi,sin,cos,tan,hypot,sqrt,atan2,asin,atan
from dataclasses import dataclass,asdict
TAU=2*pi
@dataclass(frozen=True)
class Platform:
    wheelbase:float=2640
    track:float=1450
    radius:float=300
    shaft_x:float=-235
    shaft_z:float=340
    final:float=48/12
    prop_front:float=724
    prop_back:float=2420
    bore:float=86
    throw:float=43
    rod:float=145
P=Platform()
@dataclass(frozen=True)
class Manual:
    input_pair:tuple=(24,42)
    gears:tuple=((22,44),(30,36),(36,30),None,(18,36))
    def ratio(self,g):
        if g==0:return None
        if g==4:return 1.
        a,b=self.gears[g-1 if g>0 else -1]
        return self.input_pair[1]/self.input_pair[0]*b/a*(1 if g>0 else -1)
G=Manual()
def ramp(a,b,f):
    t=min(1.,max(0.,(f-a)/(b-a)))
    return t*t*(3-2*t)
def pulse(a,b,c,d,t):return ramp(a,b,t)-ramp(c,d,t)
def controls(t):
    """Return engine, input and rear wheel rpm, clutch travel, gear, inverse path radius, scene seconds per frame."""
    R=ramp
    if t<368:
        eng=2100-840*R(244,307,t)
        inp=2100-840*R(259,289,t)
        return eng,inp,150,pulse(224,238,309,329,t),1 if t<=253 else (2 if t>=294 else 0),0,1/560
    if t<560:
        wheel=150*(1-R(484,540,t))
        eng=wheel*8.4 if t<501 else 850+(150*(1-R(484,540,501))*8.4-850)*(1-R(501,519,t))
        inp=wheel*8.4 if t<509 else 150*(1-R(484,540,509))*8.4*(1-R(509,535,t))
        return eng,inp,wheel,R(488,501,t),2 if t<509 else 0,pulse(400,435,472,529,t)/8250,1/48
    wheel=-62*pulse(578,597,621,642,t)
    return 850+18*pulse(578,597,621,642,t),-14*wheel,wheel,1-pulse(578,597,608,620,t),-1 if t<650 else 0,0,1/48 if t<648 else 1/560
def solve(ch=P,end=864):
    st=dict(x=0.,y=0.,yaw=0.,travel=0.,crank=0.,input=0.,case=0.,time=0.,fl=0.,fr=0.,rl=0.,rr=0.)
    result=[]
    for f in range(end+1):
        if f:
            for j in range(8):
                e,h,n,cl,g,k,dt=controls(f-1+(j+.5)/8)
                dt/=8
                da=dt*TAU/60
                ds=da*n*ch.radius
                angle=k*ds
                scale=1-angle*angle/24
                for axis,fun in [('x',cos),('y',sin)]:st[axis]-=ds*scale*fun(st['yaw']+.5*angle)
                st['yaw']+=angle
                st['travel']+=ds
                st['crank']+=e*da
                st['input']+=h*da
                st['case']+=n*da
                st['time']+=dt
                for d,key in [(-1,'l'),(1,'r')]:
                    fac=1+k*d*ch.track/2
                    st['r'+key]+=n*da*fac
                    st['f'+key]+=n*da*hypot(fac,k*ch.wheelbase)
        e,h,n,cl,g,k,dt=controls(f)
        q=st.copy()
        q.update(frame=f,rpm=e,inp=h,wheel=n,clutch=cl,gear=g,k=k,
            main=ch.final*q['case'],lay=-q['input']*24/42,
            sleeve12=13*(1-ramp(238,254,f))-13*pulse(293,307,501,510,f),
            reverse=12*pulse(544,559,644,655,f),frontlift=43*pulse(657,671,674,691,f),
            rearlift=37*pulse(692,705,710,730,f),explode=pulse(736,785,813,864,f))
        for d,key in [(-1,'l'),(1,'r')]:q['steer'+key]=atan2(k*ch.wheelbase,1+k*d*ch.track/2)
        beta=atan2(ch.shaft_z-ch.radius-q['rearlift'],ch.prop_back-ch.prop_front)
        a=-q['main']
        q['beta']=beta
        q['joint']=a+atan2((cos(beta)-1)*sin(a)*cos(a),cos(a)**2+cos(beta)*sin(a)**2)
        result.append(q)
    return result
def valve(angle,exhaust):
    center=1.5*pi if exhaust else 2.5*pi
    d=(angle-center+TAU)%(2*TAU)-TAU
    return 9*(.5+.5*cos(pi*d/(pi*.50))) if abs(d)<pi*.50 else 0
def cylinder(angle,index,ch=P):
    a=angle-(0,3,1,2)[index]*pi
    y=ch.throw*sin(a)
    z=ch.throw*cos(a)
    return y,z,z+sqrt(ch.rod**2-y**2),asin(y/ch.rod),valve(a,False),valve(a,True),a%(2*TAU)
def validate(rows):
    err={}; observed=set()
    def ck(key,h):err[key]=max(err.get(key,0.),abs(h))
    for q in rows:
        g=q['gear'];observed.add(g)
        if g:ck('gear_rpm',q['inp']-G.ratio(g)*P.final*q['wheel'])
        if q['clutch']<1e-9:ck('clutch_rpm',q['rpm']-q['inp'])
        ck('differential_rad',q['rr']+q['rl']-2*q['case'])
        ck('rear_path_mm',(q['rr']-q['rl'])*P.radius-q['yaw']*P.track)
        for i in range(4):
            y,z,h,r,u,v,cycle=cylinder(q['crank'],i)
            ck('rod_mm',hypot(y,h-z)-P.rod)
            assert h+38+max(u,v)<234
    assert observed=={0,1,2,-1}
    assert abs(rows[224]['crank']/TAU-14)<1e-6 and abs(rows[224]['case']/TAU-1)<1e-6
    assert max(err.values())<1e-6,err
    return err
if __name__=='__main__':
    rows=solve()
    print(validate(rows))
    print([(q['frame'],round(q['x']),round(q['y']),round(q['yaw']*180/pi,1)) for q in rows[::96]])
    rows[103]['rl']+=.01
    try:validate(rows)
    except AssertionError:print('Rejected 0.01 rad wheel error')
    else:raise RuntimeError('missed fault')

def gearbox_bench():
    """Independent stationary bench runs. Switch only between takes, 80 frames each."""
    shots=[]
    for gear in [1,2,3,4,0,-1]:
        for t in range(80):
            f=len(shots)
            h=TAU*t/24
            main=h/G.ratio(gear) if gear else 0
            c=main/4
            beta=atan2(P.shaft_z-P.radius,P.prop_back-P.prop_front)
            a=-main
            shots.append(dict(frame=f,gear=gear,x=0,y=0,yaw=0,explode=0,crank=h,input=h,main=main,lay=-4*h/7,case=c,beta=beta,
                joint=a+atan2((cos(beta)-1)*sin(a)*cos(a),cos(a)**2+cos(beta)*sin(a)**2),
                fl=0,fr=0,rl=c,rr=c,steerl=0,steerr=0,clutch=0,sleeve12={1:13,2:-13}.get(gear,0),
                sleeve34={3:13,4:-13}.get(gear,0),reverse=12 if gear==-1 else 0,frontlift=0,rearlift=0))
    return shots
