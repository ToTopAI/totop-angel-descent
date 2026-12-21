"""Bronze trefoil and crocketed finial. Rounds, collars, ogee rods and open counterforms."""
import numpy as np
from camera import *
from scipy.ndimage import map_coordinates
def unit(v):
    s=np.array(v,dtype='f')
    return s/np.maximum(np.linalg.norm(s,axis=-1,keepdims=True),1e-6)
def model():
    survey=np.load('data/nave.npz')['vertices'].reshape(-1,310,8)
    vertices=[];faces=[]
    def mapped(x,y):
        # Sightline measurements in the upper reference camera, constrained to the finial.
        ref=np.array([float(map_coordinates(survey[:,:,k],[[y/3],[x/3]],order=1)[0]) for k in range(3)])
        height=168.71+(192.-y)*.225
        return ref*height/ref[1]
    def surface(pos,normal,m):
        start=len(vertices);n=pos.shape[1]
        vertices.extend(np.concatenate([pos,normal,np.zeros((*pos.shape[:2],1))+m],-1).reshape(-1,7))
        i=start+np.arange(np.prod(pos.shape[:2])).reshape(*pos.shape[:2])[:-1,:-1,None,None]
        faces.append((i+np.array([[0,n,1],[1,n,n+1]])).reshape(-1))
    def tube(x,y,size,m=0.):
        v=np.array([mapped(a,b) for a,b in zip(x,y)])
        t=unit(np.gradient(v,axis=0))
        b=unit(np.cross(t,unit(v)));n=unit(np.cross(b,t))
        h=np.linspace(0,2*pi,13)[None,:,None]
        normal=np.cos(h)*n[:,None,:]+np.sin(h)*b[:,None,:]
        rad=.113*np.broadcast_to(np.asarray(size),(len(v),))
        surface(v[:,None,:]+normal*rad[:,None,None],normal,m)
    def knob(x,y,r,s=1.,m=1.):
        p=mapped(x,y)
        t,h=np.meshgrid(np.linspace(0,2*pi,19),np.linspace(-pi/2,pi/2,11))
        e=unit(p);b=unit(np.cross([1.,0.,0.],e)); n=unit(np.cross(e,b))
        normal=n[None,None,:]*(np.cos(t)*np.cos(h))[...,None]+e[None,None,:]*(np.sin(t)*np.cos(h))[...,None]+b[None,None,:]*np.sin(h)[...,None]*s
        surface(p[None,None,:]+normal*r*.112,unit(normal),m)
    def centre(t):return 381.29-(t-169.1)*.019
    def yline(x):return 169.05-(x-381.29)*.155
    y=np.linspace(153.8,197.,52)
    tube(centre(y),y,.951+.144*np.abs(y-169.)/17.)
    x=np.linspace(358.45,404.,57)
    tube(x,yline(x),.902+.069*np.abs(x-381.3)/22.)
    # Collared ends and three open lobes in each direction.
    for vx,vy in [(-1,.155),(1,-.155),(.019,-1)]:
        distance=21.41 if vx in (-1,1) else 14.41
        cx=381.29+vx*distance;cy=169.05+vy*distance
        for dx,dy in [(vx,vy),(-vy,vx),(vy,-vx)]:
            theta=np.linspace(.0,2*pi,49)
            ox=cx+dx*1.84;oy=cy+dy*1.84
            tx=ox+1.693*np.cos(theta)
            ty=oy+1.682*np.sin(theta)
            tube(tx,ty,.502+.072*np.cos(2.*theta))
            knob(ox+dx*1.666,oy+dy*1.666,.568,.95,1.)
        knob(cx,cy,.988,1.,1.)
        knob(cx-1.85*vx,cy-1.82*vy,1.08,.934,.54)
    knob(381.29,169.05,2.33,1.01)
    for height,r,w in [(172.1,1.52,1.037),(166.1,1.37,1.),(188.41,1.53,.497),(190.11,2.18,.39),(191.56,2.57,.37),(193.4,3.03,1.18),(197.55,2.82,1.)]:
        knob(centre(height),height,r,w,.91)
    return np.asarray(vertices,'f'),np.concatenate(faces).astype('i')
class Pass:
    def __init__(self,r):
        self.r=r
        v,i=model()
        r.mesh('finial','finial',v,'3f 3f 1f',('P','N','alloy'),i)
    def render(self):
        r=self.r
        if r.t<5.39:return
        r.alpha(False,True)
        r.draw('finial')
        r.alpha(True,True)
if __name__=='__main__':
    v,i=model()
    print('Finial',len(v),len(i)//3,np.min(v[:,:3],axis=0),np.max(v[:,:3],axis=0))
