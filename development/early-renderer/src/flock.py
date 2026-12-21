"""A loose flock circling the belfry. Units are metres, including birds."""
from camera import *
from scipy.interpolate import CubicSpline
import numpy as np
def normalize(x):
    return x/np.maximum(.00001,np.linalg.norm(x,axis=-1,keepdims=True))
def grid(cols,rows,start):
    a=np.arange(rows*cols,dtype='i').reshape(rows,cols)[:-1,:-1,None,None]+start
    return (a+np.array([[0,cols,1],[1,cols,cols+1]])).reshape(-1)
def pigeon():
    # local xyz for body. z points toward the beak.
    vs=[];fs=[]
    def surface(v):
        rows,cols=v.shape[:2]
        fs.append(grid(cols,rows,len(vs)))
        vs.extend(v.reshape(-1,4))
    def oval(offset,size,tilt,kind):
        u,v=np.meshgrid(np.linspace(-np.pi,np.pi,11),np.linspace(-np.pi*.5,np.pi*.5,7))
        x,y,z=np.cos(v)*np.sin(u)*size[0],np.cos(v)*np.cos(u)*size[1],np.sin(v)*size[2]
        surface(np.stack([x+offset[0],y*np.cos(tilt)+z*np.sin(tilt)+offset[1],z*np.cos(tilt)-y*np.sin(tilt)+offset[2],x*0+kind],-1))
    oval((0,0,-.006),(.052,.053,.139),.12,0.)
    oval((0,.027,.092),(.037,.037,.073),.43,0.)
    oval((0,.046,.149),(.032,.028,.043),.0,0.)
    oval((0,.043,.192),(.008,.008,.031),-.09,0.)
    for side in (-1.,1.):
        # A mildly swept leading edge, ragged tips on the primaries and a distinct wrist.
        span=[.018,.062,.095,.154,.188,.221,.246,.268,.288,.30,.307,.314,.318,.321,.332,.346]
        front=[.053,.069,.088,.086,.074,.062,.052,.04,.025,.012,.003,-.010,-.018,-.024,-.043,-.064]
        back=[-.074,-.094,-.105,-.098,-.088,-.093,-.088,-.096,-.087,-.106,-.089,-.10,-.081,-.093,-.082,-.064]
        v=[]
        for i,s in enumerate(span):
            v.append([[s*side,.013+.011*np.sin(t*pi),front[i]*(1-t)+back[i]*t,side] for t in [0.,.39,.7,1.]])
        surface(np.array(v))
    tail=[]
    for t in np.linspace(0.,1.,6):
        tail.append([[i*(.023+.045*t),-.017-.007*t-.009*i*i,-.066-.141*t+.024*t*i*i,2.] for i in np.linspace(-1.,1.,9)])
    surface(np.array(tail))
    return np.asarray(vs),np.concatenate(fs)
schedule=np.array([
  [5.1,-8,82,35],[5.85,-6.,85,35.4],[6.22,-3.01,87,34.3],
  [7.36,6.9,93,27.2],[8.38,18.12,98.1,21.7],[9.49,25.7,101.,20.7],
  [10.72,21.74,105.,27.94],[11.93,9.1,103.28,30.1],[13.36,-6.,99.,24.19],
  [14.92,-17.,93.2,23.82],[16.01,-19.64,85.,19.1],
  [17.39,-13.3,76.1,13.6],[18.46,-5.61,70.,10.91],[19.72,6.13,69.,10.57],
  [20.71,15.57,66.28,6.75],[21.53,23.,65.2,.65],[22.74,31.4,64.8,-7.57],[24.,44.,64.,-16.]])
N=24
class Pass:
    def __init__(self,r):
        self.r=r
        v,faces=pigeon()
        rng=np.random.default_rng(633169)
        self.seeds=rng.random((N,7))
        self.delay=(self.seeds[:,0]-.5)*.97
        delta=rng.normal(size=(N,len(schedule),3))*[1.13,2.,1.21]
        d=rng.normal(size=(N,1,3))*[2.23,4.16,2.42]
        start=rng.normal(size=(N,1,3))*[.69,2.73,.34]
        start[:,:,2]=abs(start[:,:,2])
        spread=np.clip((schedule[:,0]-6.2)/1.5,0.,1.)[None,:,None]
        shape=schedule[None,:,1:]+(d+delta)*spread+start*(1.-spread)
        shape+=np.gradient(schedule[:,1:],schedule[:,0],axis=0)[None,:,:]*self.delay[:,None,None]*spread
        # Six pigeons bank into the foreground as the distant flock circles high.
        # Their wingspans stay fixed while the approach changes the apparent scale.
        near=np.array([2,7,10,12,14,15])
        pathshape=np.array([
            [-.94, .3, .673, 37.],[-.31, .11, .628, 44.],[1.73, .38, .631, 39.],
            [1.04,-.04,.551,31.5], [.28,.29,.719,40.],[-.44,.27,.585,36.5]])
        for j,(i,(offset,slant,row,alt)) in enumerate(zip(near,pathshape)):
            for k,t in enumerate(schedule[:,0]):
                q=step(10.95,18.85,t)
                relative=t-19.
                vx=(7.12+slant)*(1.18 if j==2 else 1.)
                u=vx*relative+offset*2.46
                z=(row-.5)*alt*.862+.052*alt+1.57*cos(.81*relative+j)-relative*(1.37+slant)
                loc=np.array([u,alt+.59*relative*relative+1.57*sin(.72*relative+j-.33),z])
                shape[i,k,:]=shape[i,k,:]*(1.-q)+loc*q
        self.seeds[near,4]=np.array([.64,.796,.57,.83,.82,.69])
        self.path=CubicSpline(schedule[:,0],shape,axis=1)
        self.centres=shape
        r.mesh('pigeons','pigeon',v,'4f',('localP',),faces)
    def frames(self,t):
        pts=self.path(t)
        vel=self.path(t,1)
        a=self.path(t,2)
        seeds=self.seeds
        f=(t-6.)*np.pi*2.*(4.15+1.86*seeds[:,1])+.84*np.sin(3.*t+seeds[:,2]*6.2)+seeds[:,3]*5.
        beat=np.cos(t*(1.82+seeds[:,3])*pi*.53+seeds[:,6]*6.12)
        glide=np.clip((beat-.46)/.43,0.,1.)*step(7.58,8.7,t)
        glide=np.maximum(glide,.58*step(17.87,19.12,t)*(1.-step(19.96,21.37,t))*np.sin(seeds[:,4]*9.82)**2)
        if t>7:
            pts[:,1]+=.072*np.sin(3.11*t+seeds[:,3]*5.)
        pts[:,1]+=.013*np.cos(f)
        fore=normalize(vel)
        right=normalize(np.cross([0.,1.,0.],fore))
        top=np.cross(fore,right)
        bank=-np.arctan2((right*a).sum(-1),10.65)*.67+.124*np.sin(t*2.1+seeds[:,5]*pi*2.)
        cb=np.cos(bank)[:,None];sb=np.sin(bank)[:,None]
        rt=right*cb+top*sb;up=top*cb-right*sb
        scale=.8+.34*seeds[:,4]
        return np.column_stack([pts,scale,rt,f,up,glide,fore,seeds[:,6]]).astype('f')
    def render(self):
        r=self.r
        if r.t<5.25 or r.t>22.89:return
        r.alpha(False,True)
        poses=self.frames(r.t)
        r.draw('pigeons',params={'bones':poses},instances=N)
        r.alpha(True,True)
