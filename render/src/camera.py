"""Virtual shoulder rig. All shot times are in seconds."""
import numpy as np
from scipy.interpolate import CubicHermiteSpline
from math import *
def herm(keys):
    t,v,d=np.array(keys,dtype=float).T
    return CubicHermiteSpline(t,v,d,extrapolate=True)
def step(a,b,t):
    f=max(0,min(1,(t-a)/(b-a)))
    return f*f*(3.-2.*f)
# Angular position in degrees, angular velocity in degrees/sec. A small focus-breathing adjustment on the involuntary step back.
pitch=herm([(-.5,9.2,1.2),(0,10.95,1.35),(1.6,13.58,2.41),(2.8,18.0,6.8),(4.55,38.5,14.5),(5.76,54.6,10.4),(6.97,61.93,1.74),(7.6,62.3,-.26),(8.24,62.23,.58),(9.55,65.47,3.88),(11.54,75.59,2.2),(12.24,76.3,.91),(13.78,81.5,5.22),(15.88,86.52,1.3),(17.1,87.09,.12),(18.65,87.32,.39),(20.25,87.73,.02),(21.36,87.45,-.07),(21.74,87.63,1.16),(22.04,88.41,.13),(22.41,87.13,-1.65),(22.81,87.08,.61),(23.8,87.35,.13),(28.,87.2,0)])
yaw=herm([(-1,-1.81,.2),(0,-.65,.28),(1.65,-.68,-.12),(3.55,-1.01,-.14),(5.11,-1.38,.33),(6.9,-.81,.14),(7.8,-.64,.11),(9.7,-.34,.3),(11.6,.05,-.08),(13.8,-.29,-.05),(16.45,.13,.14),(17.77,.27,-.04),(19.74,.04,.08),(21.26,.31,.068),(21.66,.26,-.32),(22.19,-.26,-.12),(23.76,-.034,.11),(28,0,0)])
roll=herm([(-1,-.42,-.5),(0,-.55,.49),(2.7,.39,.1),(4.6,-.35,-.13),(6.9,.42,.17),(8.9,.53,-.16),(11.7,-.27,.06),(14.6,.55,.29),(17.2,.26,-.15),(19.6,-.26,-.11),(21.55,.27,.04),(22.09,.99,.65),(22.65,.58,-.74),(23.78,.49,.13),(28,0,0)])
def movement(t,hero=False,steady=False):
    if hero:
        # drifting aerial rig in kilometres
        k=(t-23.75)/4.25
        m=1.33*k-.33*k*k
        pos=[-.091+.167*m,.46+.067*m,.265-.551*m]
        return np.array(pos,'f'),16.41+.97*m,-.044-.137*m,-.36+.475*m,1.106-.063*m
    walk=1-step(2.55,3.65,t)
    shift=step(21.87,22.45,t)
    trem=step(21.63,21.93,t)*(1.-step(22.1,23.45,t))
    # camera at eye height. Human walk has a vertical bounce at twice the lateral frequency.
    p=.93*2*pi*(t-.09)
    breath=.027*sin(2.69*t+1.45)
    sway=walk+.58*trem
    stepX=.032*sin(p+.41)*sway
    stepY=.047*sin(2*p-.27)*sway
    z=-1.93*max(1.-max(0,t)/3.75,0)**1.33-.546*shift
    if t<3.7:z+=.033*cos(2*p)*walk
    pos=[-.35*(1.-step(-.24,2.68,t))+stepX+breath+.129*shift,stepY+breath-.154*shift-.096*exp(-((t-22.084)/.139)**2),z]
    a=float(pitch(t))+.11*sin(1.67*t+.6)+.028*sin(6.22*t+2.8)+.014*sin(13.8*t)+.13*sin(2*p+.64)*walk
    b=float(yaw(t))+.081*sin(1.98*t+.23)+.042*sin(4.78*t)+.012*cos(14.9*t)+.18*sin(p+.82)*walk
    r=float(roll(t))+.11*sin(3.1*t)+.077*sin(p-.3)*walk
    shake=trem*.145+.012*step(8.,11.,t)*(1.-step(19.8,21.,t))+.04*step(5.95,6.04,t)*(1-step(6.04,6.8,t))
    a+=shake*(.74*sin(30.*t)+.53*sin(57.*t+2.7))
    b+=shake*.77*sin(39.*t+1.3)
    r+=shake*1.35*cos(27.*t+.4)
    return np.array(pos,'f'),a,b,r,(1930./1648.)*(1.-.017*shift)
def axes(p,y,r):
    a,b,c=map(radians,(p,y,r))
    up=np.array([0.,cos(a),-sin(a)])
    fw=np.array([sin(b),cos(b)*sin(a),cos(b)*cos(a)])
    rt=np.cross(up,fw)
    return np.array([rt*cos(c)+up*sin(c),up*cos(c)-rt*sin(c),fw],'f')
def look(t,hero=None):
    if hero is None: hero=t>=23.75
    pos,p,y,r,focal=movement(t,hero)
    return pos,axes(p,y,r),focal
def project(P,t,hero=None):
    pos,cam,f=look(t,hero)
    proj=(np.asarray(P)-pos)@cam.T
    w=proj[...,2]
    return np.stack([.5+proj[...,0]*f*16/9/w,.5-proj[...,1]*f/w,w],-1)
def location(u,v,depth,t,hero=None):
    pos,cam,f=look(t,hero)
    return pos+(np.asarray([(u-.5)*9/16/f,(.5-v)/f,1.])@cam)*depth
if __name__=="__main__":
    for a in range(0,24):print(a,np.round(movement(a)[1:],2),project((-9.88,182.52,31.18),a))
