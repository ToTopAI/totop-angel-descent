"""Fine octagonal stone ribs, crockets and tracery on the upper spire."""
import numpy as np, cv2 as cv
from scipy.ndimage import map_coordinates
from iron import unit
from math import sin,cos,pi
def material(mat):
    rgba=mat[:620,245:517]
    y,x=np.mgrid[0:620,245:517].astype('f')
    col=rgba[:,:,:3].astype('f')
    r,g,b=cv.split(col)
    # The cool flecks recorded through the pierced stone are openings, not painted masonry.
    sky=np.clip((b-142.)/58.,0,1)*np.clip((r-134.)/57.,0,1)*np.clip((46.-r+b)/34.,0.,1.)
    inside=np.clip(((y-174.)*.17+5.-abs(x-377.))/4.,0,1)
    inside*=np.clip((y-224.)/51.,0.,1.)*np.clip((528.-y)/48.,0.,1.)
    sky=sky*inside
    alpha=rgba[:,:,3].astype('f')*(1-sky)
    k=col-cv.GaussianBlur(col,(0,0),1.21)
    detail=col+np.clip(k*.71,-21.,27.)
    # Neutralise baked light at the inner border so the clouds behind the tower can shine through.
    detail=detail*(1.-.47*np.sqrt(sky[:,:,None]))
    blend=np.clip((631.-y)/87.,0.,1.)*np.clip((121.-abs(x-377.))/11.,0.,1.)
    rgba[:,:,:3]=np.uint8(np.clip(col+(detail-col)*blend[:,:,None],0,255))
    rgba[:,:,3]=np.uint8(alpha)
def model():
    tab=np.load('data/nave.npz')['vertices'].reshape(-1,310,8)
    # Evaluate station depth and sightline directly on the calibrated tower grid.
    knots=np.arange(162,642)
    tx=tab[54:214,126,:3]
    z=lambda h:np.interp(h,knots[::3],tx[:,2])
    ty=lambda h:np.interp(h,knots[::3],tx[:,1])
    cx=lambda h:np.interp(h,knots[::3],tx[:,0])
    dx=lambda h:np.interp(h,knots[::3],(tab[54:214,129,0]-tab[54:214,123,0])/18.)
    def xyz(x,y):
        h=ty(y);a=(x-378)*dx(y)+cx(y)
        return np.stack([a,h,z(y)],-1)*.986
    pts=[];faces=[]
    def surface(pos,n,tex,role):
        t=np.stack([np.broadcast_to(tex[:,0,None],pos.shape[:2]),np.broadcast_to(tex[:,1,None],pos.shape[:2]),np.full(pos.shape[:2],role)],-1)
        start=len(pts)
        pts.extend(np.concatenate([pos,n,t],-1).reshape(-1,9))
        rows,cols=pos.shape[:2]
        i=np.arange(rows*cols).reshape(rows,cols)[:-1,:-1,None,None]+start
        faces.append((i+np.array([[0,cols,1],[1,cols,cols+1]])).reshape(-1))
    def section(x,y,w,role):
        v=xyz(x,y)
        t=unit(np.gradient(v,axis=0))
        e=unit(np.cross(t,unit(v)));n=unit(np.cross(e,t))
        aa=np.linspace(0.,np.pi*2,10)[None,:,None]
        N=n[:,None,:]*np.cos(aa)+e[:,None,:]*np.sin(aa)
        endcap=np.clip((530.-y)/46.,0.,1.)
        endcap=np.where(y<471.,1.,endcap)
        if len(y)>65:
            endcap=np.minimum(endcap,np.clip((y[-1]-y)/(23.+.044*(y[-1]-y[0])),0.,1.))
        P=v[:,None,:]+N*(np.asarray(w)*dx(y)*.867*endcap)[:,None,None]
        surface(P,N,np.stack([x,y],-1),role)
    def cen(y):return np.interp(y,[190,230,306,361,428,490,540],[380.1,379.,377.52,376.6,376.,375.5,375.])
    def rad(y):return np.interp(y,[190,216,244,304,360,425,482,541],[1.5,6.4,12.,24.6,36.4,51.9,60.5,71.])
    def finial(x,y,s,role):
        family=[(.0,.03),(.8,.251),(1.35,.81),(2.,.65),(2.67,1.25),(3.97,1.03),(4.82,.65),(6.1,.16)]
        h,r=np.array(family).T
        e=np.linspace(0.,np.pi*2,11)
        v=xyz(x,y)
        normal=unit(v)
        b=unit(np.cross([1.,0.,0.],normal))
        n=unit(np.cross(normal,b))
        hit=np.cos(e)[:,None]*n+np.sin(e)[:,None]*normal
        norm=unit(hit[None]+np.gradient(r)[:,None,None]*b)
        pos=v+(b[None,None]*(h[:,None,None]-3.)+hit[None]*r[:,None,None])*dx(y)*s
        tex=np.stack([np.full_like(h,x),np.full_like(h,y)],-1)
        surface(pos,norm,tex,role)
    y=np.linspace(202.,477.,91)
    section(cen(y),y,.59+.0051*(y-191.),.37)
    for side in [-1.,1.]:
        h=np.linspace(203.,537.,136)
        for f,w,role in [(.959,1.36,.2),(.893,.59,.31),(.511,1.37,.61),(.43,.49,.7)]:
            section(cen(h)+side*rad(h)*f,h,w*(.561+(h-200)*.0031),role)
        stations=[218,228,240,256,268,281,302,325,351,379,406,435,463,491]
        for i,station in enumerate(stations):
            s=station-1.87*side
            w=.72+.0029*(station-204)
            for p in [0,1]:
                t=np.linspace(.0,1.,9)
                y0=s+(p-.5)*2.4*w
                x=cen(s)+side*(rad(s)-.66+t*(4.21+.31*p)*w)
                yy=y0+(.89*t-3.92*t*t)*w
                section(x,yy,w*(.76+.33*np.sin(t*pi)),.32+.26*p)
                finial(x[-1],yy[-1]-1.88*w,.872*w,.25+.11*p)
        for lo,hi in [(249,282),(281,314),(310,346),(343,382),(380,422),(417,456),(452,500)]:
            t=np.linspace(0,1,17)
            yy=lo+(hi-lo)*t
            width=rad(hi)*.373
            offset=.21+.79*np.sin(t*pi*.459)
            x=cen(yy)+side*width*offset
            section(x,yy,np.full_like(yy,.43+.0033*(lo-236)),.49)
            if lo>305:
                yy=lo+4+(hi-lo)*.347*t
                x=cen(yy)+side*width*(.92-.86*t)
                section(x,yy,np.full_like(yy,.38+.0011*(lo-236)),.441)
    return np.asarray(pts,'f'),np.concatenate(faces)
class Pass:
    def __init__(self,r):
        self.r=r
        v,i=model()
        r.mesh('tracery','stone',v,'3f 3f 3f',('P','N','attr'),i)
    def render(self):
        r=self.r
        if r.t<4.5:return
        r.alpha(False,True)
        r.draw('tracery',tex={'wall':r.wall})
        r.alpha(True,True)
